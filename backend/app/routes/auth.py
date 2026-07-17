from flask import Blueprint, request
from flask_jwt_extended import (
    jwt_required, get_jwt_identity, get_jwt, 
    create_access_token, create_refresh_token
)
from app.middleware.auth import get_current_user
from app.services import auth_service
from app.schemas import (
    user_private_schema, user_registration_schema, 
    user_profile_update_schema, user_preference_schema
)
from app.utils.response import (
    success_response, error_response, created_response,
    unauthorized_response, validation_error_response
)
from app.extensions import db
import os
import uuid
from werkzeug.utils import secure_filename

auth_bp = Blueprint("auth", __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_AVATAR_SIZE = 2 * 1024 * 1024  # 2MB


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user"""
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    errors = []
    if not data.get("firstName"):
        errors.append({"field": "firstName", "message": "First name is required"})
    if not data.get("lastName"):
        errors.append({"field": "lastName", "message": "Last name is required"})
    if not data.get("email"):
        errors.append({"field": "email", "message": "Email is required"})
    if not data.get("password"):
        errors.append({"field": "password", "message": "Password is required"})
    elif len(data.get("password", "")) < 8:
        errors.append({"field": "password", "message": "Password must be at least 8 characters"})
    
    if errors:
        field_errors = {e["field"]: e["message"] for e in errors}
        return validation_error_response(field_errors)
    
    try:
        user = auth_service.register_user(data)
    except auth_service.AuthServiceError as e:
        return error_response(e.message, e.status_code)
    
    tokens = auth_service.generate_tokens(user)
    onboarding = auth_service.check_onboarding_status(user)
    
    user_data = user_private_schema.dump(user)
    user_data["preferences"] = user_preference_schema.dump(user.preferences) if user.preferences else None
    
    return success_response({
        "token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "user": user_data,
        "onboarding_required": onboarding["onboarding_required"],
        "onboarding_steps": onboarding["onboarding_steps"]
    }, "Registration successful")


@auth_bp.route("/login", methods=["POST"])
def login():
    """Login user"""
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    email = data.get("email", "")
    password = data.get("password", "")
    
    if not email or not password:
        return error_response("Email and password are required", 400)
    
    try:
        user = auth_service.login_user(email, password)
    except auth_service.AuthServiceError as e:
        return error_response(e.message, e.status_code)
    
    tokens = auth_service.generate_tokens(user)
    onboarding = auth_service.check_onboarding_status(user)
    
    user_data = user_private_schema.dump(user)
    user_data["preferences"] = user_preference_schema.dump(user.preferences) if user.preferences else None
    
    return success_response({
        "token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "user": user_data,
        "onboarding_required": onboarding["onboarding_required"],
        "onboarding_steps": onboarding["onboarding_steps"]
    })


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    
    return success_response({"access_token": access_token})


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    """Logout user - block token"""
    jwt_data = get_jwt()
    jti = jwt_data.get("jti")
    
    if jti:
        auth_service.logout_user(jti)
    
    return success_response(message="Logged out successfully")


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    """Get current user profile"""
    user = get_current_user()
    if not user:
        return unauthorized_response("User not found")
    
    user_data = user_private_schema.dump(user)
    user_data["preferences"] = user_preference_schema.dump(user.preferences) if user.preferences else None
    
    completion = auth_service.get_profile_completion(user)
    user_data["profile_completion"] = completion
    
    return success_response(user_data)


@auth_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_me():
    """Update current user profile"""
    user = get_current_user()
    if not user:
        return unauthorized_response("User not found")
    
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    try:
        user = auth_service.update_profile(user, data)
    except Exception as e:
        return error_response(str(e), 400)
    
    user_data = user_private_schema.dump(user)
    user_data["preferences"] = user_preference_schema.dump(user.preferences) if user.preferences else None
    
    completion = auth_service.get_profile_completion(user)
    user_data["profile_completion"] = completion
    
    return success_response(user_data)


@auth_bp.route("/preferences", methods=["PUT"])
@jwt_required()
def update_preferences():
    """Update user preferences"""
    user = get_current_user()
    if not user:
        return unauthorized_response("User not found")
    
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    preference = auth_service.update_preferences(user, data)
    
    return success_response(user_preference_schema.dump(preference))


@auth_bp.route("/password", methods=["POST"])
@jwt_required()
def change_password():
    """Change user password"""
    user = get_current_user()
    if not user:
        return unauthorized_response("User not found")
    
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    old_password = data.get("old_password", "")
    new_password = data.get("new_password", "")
    
    if not old_password or not new_password:
        return error_response("Old and new password are required", 400)
    
    if len(new_password) < 8:
        return error_response("New password must be at least 8 characters", 400)
    
    try:
        auth_service.change_password(user, old_password, new_password)
    except auth_service.AuthServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response(message="Password changed successfully")


@auth_bp.route("/avatar", methods=["POST"])
@jwt_required()
def upload_avatar():
    """Upload user avatar"""
    user = get_current_user()
    if not user:
        return unauthorized_response("User not found")
    
    if 'avatar' not in request.files:
        return error_response("No avatar file provided", 400)
    
    file = request.files['avatar']
    
    if file.filename == '':
        return error_response("No file selected", 400)
    
    if not allowed_file(file.filename):
        return error_response("Invalid file type. Allowed: png, jpg, jpeg, gif, webp", 400)
    
    file.seek(0, 2)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > MAX_AVATAR_SIZE:
        return error_response("File too large. Maximum size is 2MB", 400)
    
    upload_folder = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'uploads', 'avatars')
    os.makedirs(upload_folder, exist_ok=True)
    
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"avatar_{user.id}_{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(upload_folder, filename)
    
    file.save(filepath)
    
    avatar_url = f"/uploads/avatars/{filename}"
    user.avatar_url = avatar_url
    db.session.commit()
    
    return success_response({"avatar_url": avatar_url}, "Avatar uploaded successfully")


@auth_bp.route("/onboarding", methods=["POST"])
@jwt_required()
def onboarding():
    """Process onboarding step"""
    user = get_current_user()
    if not user:
        return unauthorized_response("User not found")
    
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    step = data.get("step", 1)
    
    if step == 1:
        profile_data = {}
        if "firstName" in data:
            profile_data["firstName"] = data["firstName"]
        if "lastName" in data:
            profile_data["lastName"] = data["lastName"]
        if "phone" in data:
            profile_data["phone"] = data["phone"]
        
        if profile_data:
            user = auth_service.update_profile(user, profile_data)
    
    elif step == 2:
        profile_data = {}
        if "defaultAddress" in data:
            profile_data["defaultAddress"] = data["defaultAddress"]
        if "city" in data:
            profile_data["city"] = data["city"]
        if "zipCode" in data:
            profile_data["zipCode"] = data["zipCode"]
        
        if profile_data:
            user = auth_service.update_profile(user, profile_data)
    
    elif step == 3:
        prefs_data = {}
        if "vegetarian" in data:
            prefs_data["vegetarian"] = data["vegetarian"]
        if "vegan" in data:
            prefs_data["vegan"] = data["vegan"]
        if "halal" in data:
            prefs_data["halal"] = data["halal"]
        if "glutenFree" in data:
            prefs_data["gluten_free"] = data["glutenFree"]
        
        if prefs_data:
            auth_service.update_preferences(user, prefs_data)
    
    elif step == 4:
        prefs_data = {}
        if "cuisine" in data:
            prefs_data["preferred_cuisines"] = data["cuisine"]
        if "spiceTolerance" in data:
            prefs_data["spice_tolerance"] = data["spiceTolerance"]
        if "budgetMin" in data:
            prefs_data["budget_min"] = data["budgetMin"]
        if "budgetMax" in data:
            prefs_data["budget_max"] = data["budgetMax"]
        
        if prefs_data:
            auth_service.update_preferences(user, prefs_data)
    
    completion = auth_service.get_profile_completion(user)
    onboarding = auth_service.check_onboarding_status(user)
    
    next_step = step + 1 if onboarding["onboarding_required"] and step < 4 else None
    
    return success_response({
        "step": step,
        "completed": True,
        "profile_completion": completion,
        "next_step": next_step,
        "onboarding_required": onboarding["onboarding_required"]
    })