from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app.middleware.auth import get_current_user
from app.services import cart_service
from app.utils.response import success_response, error_response, created_response
from app.extensions import db

cart_bp = Blueprint("cart", __name__)


@cart_bp.route("/items", methods=["GET"])
@jwt_required()
def get_cart_items():
    """Get user's cart items"""
    try:
        user = get_current_user()
        if not user:
            return error_response("User not found", 404)
        
        items = cart_service.get_user_cart(user.id)
        
        return success_response({"items": [item.to_dict() for item in items]})
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Error in get_cart_items: {type(e).__name__}: {str(e)}", exc_info=True)
        return error_response(f"Internal error: {str(e)}", 500)


@cart_bp.route("/add", methods=["POST"])
@jwt_required()
def add_to_cart():
    """Add item to cart"""
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    items = data.get('items', [])
    if not items:
        return error_response("No items provided", 400)
    
    user = get_current_user()
    if not user:
        return error_response("User not found", 404)
    
    try:
        for item in items:
            menu_item_id = item.get('menu_item_id')
            quantity = item.get('quantity', 1)
            
            if not menu_item_id:
                return error_response("menu_item_id is required", 400)
            
            cart_service.add_to_cart(user.id, menu_item_id, quantity)
        
        return created_response(message="Items added to cart")
    except Exception as e:
        return error_response(str(e), 400)


@cart_bp.route("/items/<int:item_id>", methods=["PUT"])
@jwt_required()
def update_cart_item(item_id):
    """Update cart item quantity"""
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    quantity = data.get('quantity')
    if quantity is None:
        return error_response("quantity is required", 400)
    
    user = get_current_user()
    if not user:
        return error_response("User not found", 404)
    
    try:
        cart_service.update_cart_item(user.id, item_id, quantity)
        return success_response(message="Cart item updated")
    except Exception as e:
        return error_response(str(e), 400)


@cart_bp.route("/items/<int:item_id>", methods=["DELETE"])
@jwt_required()
def remove_from_cart(item_id):
    """Remove item from cart"""
    user = get_current_user()
    if not user:
        return error_response("User not found", 404)
    
    try:
        cart_service.remove_from_cart(user.id, item_id)
        return success_response(message="Item removed from cart")
    except Exception as e:
        return error_response(str(e), 400)


@cart_bp.route("/clear", methods=["DELETE"])
@jwt_required()
def clear_cart():
    """Clear user's cart"""
    user = get_current_user()
    if not user:
        return error_response("User not found", 404)
    
    try:
        cart_service.clear_cart(user.id)
        return success_response(message="Cart cleared")
    except Exception as e:
        return error_response(str(e), 400)
