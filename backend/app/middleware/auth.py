from functools import wraps
from flask import jsonify, request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from app.models import User


def auth_required(fn):
    """
    Decorator that requires JWT authentication.
    Returns JSON 401 on any failure - never HTML.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception as e:
            return jsonify({"error": "Unauthorized", "status": 401}), 401
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    """
    Decorator that requires admin role.
    First runs auth decorator, then checks role.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        # First check authentication
        try:
            verify_jwt_in_request()
        except Exception as e:
            return jsonify({"error": "Unauthorized", "status": 401}), 401
        
        # Then check admin role
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != "admin":
            return jsonify({"error": "Forbidden - Admin access required", "status": 403}), 403
        
        return fn(*args, **kwargs)
    return wrapper


def optional_auth(fn):
    """
    Decorator that runs JWT validation but doesn't fail if no token.
    Sets request.current_user to None if not authenticated.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            if user and user.is_active:
                request.current_user = user
            else:
                request.current_user = None
        except Exception:
            request.current_user = None
        
        return fn(*args, **kwargs)
    return wrapper


def get_current_user():
    """
    Helper that reads JWT identity, loads User from database.
    Returns None if no valid JWT present - never raises error.
    Used for optional authentication (logging user activity when logged in).
    """
    try:
        jwt_data = get_jwt()
        user_id = jwt_data.get("sub")
        
        if not user_id:
            return None
        
        user_id = int(user_id) if isinstance(user_id, str) and user_id.isdigit() else None
        if not user_id:
            return None
        
        user = User.query.get(user_id)
    except Exception as e:
        return None
    
    if not user:
        return None
    
    if not user.is_active:
        return None
    
    return user