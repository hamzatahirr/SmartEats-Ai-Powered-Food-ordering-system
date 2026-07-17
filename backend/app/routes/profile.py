from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.middleware.auth import get_current_user, admin_required
from app.services import auth_service, activity_service
from app.schemas import user_private_schema, user_preference_schema
from app.utils.response import success_response, error_response, created_response
from app.extensions import db

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("", methods=["GET"])
@jwt_required()
def get_profile():
    """
    Get full profile data for current user.
    
    Returns:
    {
        "user": { ... full private user data ... },
        "preferences": { ... nested preferences ... },
        "completion": { percentage, completed_fields, missing_fields },
        "activity_summary": { total_delivered_orders, total_amount_spent, ... }
    }
    """
    user = get_current_user()
    
    completion = activity_service.calculate_profile_completion(user)
    activity_summary = activity_service.get_user_activity_summary(user.id)
    
    user_data = user_private_schema.dump(user)
    user_data["preferences"] = user_preference_schema.dump(user.preferences) if user.preferences else None
    
    return success_response({
        "user": user_data,
        "preferences": user_data.pop("preferences", None),
        "completion": completion,
        "activity_summary": activity_summary
    })


@profile_bp.route("/completion", methods=["GET"])
@jwt_required()
def get_completion():
    """
    Get just the completion dictionary.
    
    Used when React wants to refresh percentage after an update.
    """
    user = get_current_user()
    
    completion = activity_service.calculate_profile_completion(user)
    
    return success_response(completion)


@profile_bp.route("/activity", methods=["POST"])
def log_activity_event():
    """
    Log a client-side activity event.
    
    Works with optional authentication - guests can be tracked with session_id.
    
    Request body:
    {
        "activity_type": "item_view",  // required
        "target_type": "menu_item",     // optional
        "target_id": 123,               // optional
        "session_id": "abc123",         // optional - for guest tracking
        "metadata": { ... }             // optional
    }
    
    Response:
    {
        "message": "Activity logged"
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    activity_type = data.get('activity_type')
    if not activity_type:
        return error_response("activity_type required", 400)
    
    user_id = None
    session_id = None
    
    try:
        from flask_jwt_extended import verify_jwt_in_request
        verify_jwt_in_request()
        identity = get_jwt_identity()
        user = get_current_user()
        if user:
            user_id = user.id
    except Exception:
        session_id = data.get('session_id')
    
    if not user_id and not session_id:
        return error_response("Either authentication or session_id required", 400)
    
    activity_service.log_activity(
        user_id=user_id,
        activity_type=activity_type,
        target_type=data.get('target_type'),
        target_id=data.get('target_id'),
        session_id=session_id,
        metadata=data.get('metadata'),
        request=request
    )
    
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        pass
    
    return created_response(message="Activity logged")


@profile_bp.route("/onboarding", methods=["POST"])
@jwt_required()
def submit_onboarding_step():
    """
    Submit onboarding step data.
    
    React onboarding has 4 steps matching these fields:
    - Step 1: Personal Info (firstName, lastName, phone)
    - Step 2: Delivery Address (defaultAddress, city, zipCode)  
    - Step 3: Dietary Preferences (vegetarian, vegan, halal, gluten_free)
    - Step 4: Food Preferences (cuisine, spiceTolerance, budget)
    
    Request body:
    {
        "step": 1,
        "data": {
            "firstName": "John",
            "lastName": "Doe",
            ...
        }
    }
    
    Response:
    {
        "user": { ... updated user data ... },
        "preferences": { ... updated preferences ... },
        "completion": { ... new completion ... },
        "next_step": 2  // or null if complete
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    step = data.get('step')
    step_data = data.get('data', {})
    
    if not step or step < 1 or step > 4:
        return error_response("Step must be between 1 and 4", 400)
    
    user = get_current_user()
    
    if step == 1:
        if 'firstName' in step_data:
            user.first_name = step_data['firstName']
        if 'lastName' in step_data:
            user.last_name = step_data['lastName']
        if 'phone' in step_data:
            user.phone = step_data['phone']
    
    elif step == 2:
        if 'defaultAddress' in step_data:
            user.default_address = step_data['defaultAddress']
        if 'city' in step_data:
            user.city = step_data['city']
        if 'zipCode' in step_data:
            user.country = step_data['zipCode']
    
    elif step == 3:
        if not user.preferences:
            from app.models import UserPreference
            prefs = UserPreference(user_id=user.id)
            db.session.add(prefs)
            user.preferences = prefs
        
        prefs = user.preferences
        if 'vegetarian' in step_data:
            prefs.vegetarian = step_data['vegetarian']
        if 'vegan' in step_data:
            prefs.vegan = step_data['vegan']
        if 'halal' in step_data:
            prefs.halal = step_data['halal']
        if 'gluten_free' in step_data:
            prefs.gluten_free = step_data['gluten_free']
    
    elif step == 4:
        if not user.preferences:
            from app.models import UserPreference
            prefs = UserPreference(user_id=user.id)
            db.session.add(prefs)
            user.preferences = prefs
        
        prefs = user.preferences
        if 'cuisine' in step_data:
            prefs.preferred_cuisines = step_data['cuisine']
        if 'spiceTolerance' in step_data:
            prefs.spice_tolerance = step_data['spiceTolerance']
        if 'budget' in step_data:
            if isinstance(step_data['budget'], str):
                budget_map = {
                    'low': (100, 300),
                    'medium': (300, 600),
                    'high': (600, 1000)
                }
                if step_data['budget'] in budget_map:
                    prefs.budget_min, prefs.budget_max = budget_map[step_data['budget']]
    
    db.session.commit()
    
    if user.first_name and user.last_name and user.default_address and user.city and user.preferences:
        user.profile_completed = True
        db.session.commit()
    
    completion = activity_service.calculate_profile_completion(user)
    
    next_step = None
    if completion['percentage'] < 100:
        missing = [m['field'] for m in completion['missing_fields']]
        if any(f in missing for f in ['first_name', 'last_name', 'phone']):
            next_step = 1
        elif any(f in missing for f in ['default_address', 'city']):
            next_step = 2
        elif 'dietary_preferences' in missing:
            next_step = 3
    
    user_data = user_private_schema.dump(user)
    user_data["preferences"] = user_preference_schema.dump(user.preferences) if user.preferences else None
    
    return success_response({
        "user": user_data,
        "preferences": user_data.pop("preferences", None),
        "completion": completion,
        "next_step": next_step
    })


@profile_bp.route("/update", methods=["PUT"])
@jwt_required()
def update_profile():
    """
    Update profile fields.
    
    Request body:
    {
        "firstName": "...",
        "lastName": "...",
        "phone": "...",
        "defaultAddress": "...",
        "city": "...",
        "zipCode": "...",
        "bio": "..."
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    user = get_current_user()
    
    field_map = {
        'firstName': 'first_name',
        'lastName': 'last_name',
        'phone': 'phone',
        'defaultAddress': 'default_address',
        'city': 'city',
        'zipCode': 'country',
        'bio': 'bio'
    }
    
    for frontend_field, model_field in field_map.items():
        if frontend_field in data:
            setattr(user, model_field, data[frontend_field])
    
    db.session.commit()
    
    completion = activity_service.calculate_profile_completion(user)
    
    if completion['percentage'] >= 50:
        user.profile_completed = True
        db.session.commit()
    
    user_data = user_private_schema.dump(user)
    user_data["preferences"] = user_preference_schema.dump(user.preferences) if user.preferences else None
    
    return success_response({
        "user": user_data,
        "preferences": user_data.pop("preferences", None),
        "completion": completion
    })
