from app.extensions import db
from app.models import User, UserPreference, TokenBlocklist
from flask_jwt_extended import create_access_token, create_refresh_token
import json


class AuthServiceError(Exception):
    """Custom exception for auth service errors"""
    def __init__(self, message, status_code=400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def generate_username_from_email(email):
    """Generate a unique username from email"""
    base_username = email.split('@')[0]
    username = base_username
    counter = 1
    
    while User.query.filter_by(username=username).first():
        username = f"{base_username}{counter}"
        counter += 1
    
    return username


def register_user(data):
    """
    Register a new user.
    
    Args:
        data: Dictionary with firstName, lastName, email, password
        
    Returns:
        User object
        
    Raises:
        AuthServiceError: If email or username already exists
    """
    email = data.get("email", "").lower().strip()
    first_name = data.get("firstName", "").strip()
    last_name = data.get("lastName", "").strip()
    password = data.get("password", "")
    
    # Check email uniqueness
    if User.query.filter_by(email=email).first():
        raise AuthServiceError("An account with this email already exists", 409)
    
    # Generate unique username
    username = generate_username_from_email(email)
    
    # Check username uniqueness (double-check after generation)
    if User.query.filter_by(username=username).first():
        raise AuthServiceError("Username generation failed. Please try a different email.", 409)
    
    # Create user
    user = User(
        username=username,
        email=email,
        first_name=first_name,
        last_name=last_name,
        role="customer",
        is_active=True
    )
    user.password = password
    
    db.session.add(user)
    db.session.flush()  # Get user.id
    
    # Create empty user preference record
    preference = UserPreference(user_id=user.id)
    db.session.add(preference)
    db.session.commit()
    
    return user


def login_user(email, password):
    """
    Find user by email and verify password.
    
    Args:
        email: User's email
        password: Plain text password to verify
        
    Returns:
        User object if valid credentials
        
    Raises:
        AuthServiceError: For invalid credentials or disabled account
    """
    email = email.lower().strip()
    
    user = User.query.filter_by(email=email).first()
    
    # Generic error - don't reveal which failed
    if not user or not user.verify_password(password):
        raise AuthServiceError("Invalid email or password", 401)
    
    # Check if account is disabled
    if not user.is_active:
        raise AuthServiceError("Your account has been disabled. Please contact support.", 403)
    
    return user


def generate_tokens(user):
    """
    Generate access and refresh tokens for a user.
    
    Args:
        user: User object
        
    Returns:
        Dictionary with access_token and refresh_token
    """
    # JWT identity must be a string
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }


def update_profile(user, data):
    """
    Partially update user profile.
    
    Args:
        user: User object
        data: Dictionary of fields to update
        
    Returns:
        Updated user object
    """
    # Map frontend field names to model fields
    field_mapping = {
        "firstName": "first_name",
        "lastName": "last_name",
        "phone": "phone",
        "dateOfBirth": "date_of_birth",
        "gender": "gender",
        "defaultAddress": "default_address",
        "city": "city",
        "country": "country",
        "zipCode": "zip_code",
        "bio": "bio",
        "avatarUrl": "avatar_url"
    }
    
    for frontend_field, model_field in field_mapping.items():
        if frontend_field in data and data[frontend_field] is not None:
            setattr(user, model_field, data[frontend_field])
    
    # Recompute profile completion
    user.profile_completed = user.is_profile_complete()
    
    db.session.commit()
    return user


def update_preferences(user, data):
    """
    Partially update user preferences and regenerate vector.
    
    Args:
        user: User object
        data: Dictionary of preference fields to update
        
    Returns:
        Updated UserPreference object
    """
    preference = user.preferences
    if not preference:
        preference = UserPreference(user_id=user.id)
        db.session.add(preference)
    
    # Fields that can be updated
    preference_fields = [
        "vegetarian", "vegan", "halal", "gluten_free",
        "allergens", "preferred_cuisines",
        "breakfast", "lunch", "dinner",
        "spice_tolerance", "budget_min", "budget_max"
    ]
    
    for field in preference_fields:
        if field in data and data[field] is not None:
            setattr(preference, field, data[field])
    
    db.session.commit()
    
    # Regenerate preference vector
    _regenerate_preference_vector(preference)
    
    db.session.commit()
    
    return preference


def _regenerate_preference_vector(preference):
    """
    Regenerate the preference_vector JSON float array.
    
    This vector is what the ML model reads for recommendations.
    """
    # Create a vector from preference flags and scaled values
    vector = [
        1.0 if preference.vegetarian else 0.0,
        1.0 if preference.vegan else 0.0,
        1.0 if preference.halal else 0.0,
        1.0 if preference.gluten_free else 0.0,
        preference.spice_tolerance / 5.0,  # Normalize to 0-1
        1.0 if preference.breakfast else 0.0,
        1.0 if preference.lunch else 0.0,
        1.0 if preference.dinner else 0.0,
        # Budget normalized (assuming max budget of 100)
        (preference.budget_min or 0) / 100.0,
        (preference.budget_max or 100) / 100.0,
    ]
    
    preference.preference_vector = json.dumps(vector)


def change_password(user, old_password, new_password):
    """
    Verify old password and change to new password.
    
    Args:
        user: User object
        old_password: Current password for verification
        new_password: New password to set
        
    Returns:
        True if successful
        
    Raises:
        AuthServiceError: If old password is incorrect
    """
    if not user.verify_password(old_password):
        raise AuthServiceError("Current password is incorrect", 400)
    
    user.password = new_password
    db.session.commit()
    
    return True


def logout_user(jti):
    """
    Add token JTI to blocklist to prevent reuse.
    
    Args:
        jti: JWT ID to block
        
    Returns:
        True if successful
    """
    blocked_token = TokenBlocklist(jti=jti)
    db.session.add(blocked_token)
    db.session.commit()
    return True


def check_onboarding_status(user):
    """
    Check if user needs onboarding.
    
    Returns:
        Dictionary with onboarding_required flag and steps list
    """
    # Check which steps have been set via onboarding (not just signup data)
    # Step 1: first_name, last_name, phone (all must be present)
    step1_complete = bool(user.first_name and user.last_name and user.phone)
    
    # Step 2: address, city, zip_code (all must be present)
    step2_complete = bool(user.default_address and user.city and user.zip_code)
    
    # Step 3: at least one dietary preference must be set
    step3_complete = False
    if user.preferences:
        prefs = user.preferences
        step3_complete = any([prefs.vegetarian, prefs.vegan, prefs.halal, prefs.gluten_free])
    
    # Step 4: cuisine, spice tolerance, and budget (all must be set)
    step4_complete = False
    if user.preferences:
        prefs = user.preferences
        step4_complete = bool(
            prefs.preferred_cuisines and 
            prefs.spice_tolerance and 
            prefs.budget_min and 
            prefs.budget_max
        )
    
    all_complete = step1_complete and step2_complete and step3_complete and step4_complete
    
    if all_complete:
        return {
            "onboarding_required": False,
            "onboarding_steps": []
        }
    
    # Onboarding steps for React modal
    steps = [
        {"step": 1, "title": "Personal Info", "fields": ["firstName", "lastName", "phone"], "completed": step1_complete},
        {"step": 2, "title": "Delivery Address", "fields": ["defaultAddress", "city", "zipCode"], "completed": step2_complete},
        {"step": 3, "title": "Dietary Preferences", "fields": ["vegetarian", "vegan", "halal", "gluten_free"], "completed": step3_complete},
        {"step": 4, "title": "Food Preferences", "fields": ["cuisine", "spiceTolerance", "budget"], "completed": step4_complete}
    ]
    
    return {
        "onboarding_required": True,
        "onboarding_steps": steps
    }


def get_profile_completion(user):
    """
    Get detailed profile completion status.
    
    Args:
        user: User object
        
    Returns:
        Dictionary with completion percentage and missing fields
    """
    required_fields = {
        "firstName": "Add your first name for personalized recommendations",
        "lastName": "Add your last name for order receipts",
        "phone": "Add your phone for delivery updates",
        "defaultAddress": "Add a delivery address to see local menu items",
        "city": "Add your city for location-based recommendations"
    }
    
    missing = []
    for field, message in required_fields.items():
        model_field = {
            "firstName": "first_name",
            "lastName": "last_name",
            "phone": "phone",
            "defaultAddress": "default_address",
            "city": "city"
        }.get(field)
        
        if not getattr(user, model_field, None):
            missing.append({"field": field, "message": message})
    
    completed_count = len(required_fields) - len(missing)
    percentage = int((completed_count / len(required_fields)) * 100)
    
    return {
        "percentage": percentage,
        "completed_fields": [f for f in required_fields if f not in [m["field"] for m in missing]],
        "missing_fields": missing
    }