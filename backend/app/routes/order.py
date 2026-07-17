from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.middleware.auth import get_current_user
from app.services import order_service
from app.schemas import (
    order_schema, orders_schema, order_item_schema
)
from app.utils.response import success_response, error_response, created_response, paginated_response
from app.extensions import db

order_bp = Blueprint("order", __name__)


@order_bp.route("/add", methods=["POST"])
@jwt_required()
def place_order():
    """
    Place a new order.
    
    Request body (NEW format with menu_item_id + quantity):
    {
        "items": [
            {"menu_item_id": 1, "quantity": 2, "special_instructions": "no onion"},
            {"menu_item_id": 5, "quantity": 1}
        ],
        "promo_code": "FIRST10",  // optional
        "delivery_address": "123 Main St",
        "delivery_city": "Mumbai",
        "delivery_notes": "Ring bell",  // optional
        "payment_method": "COD"  // or "CARD"
    }
    
    Response:
    {
        "order": { ... full order with items ... },
        "message": "Order placed successfully"
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    user = get_current_user()
    user_id = user.id
    
    items = data.get('items', [])
    if not items:
        return error_response("No items provided", 400)
    
    try:
        order = order_service.create_order(
            user_id=user_id,
            items=items,
            promo_code=data.get('promo_code'),
            delivery_address=data.get('delivery_address'),
            delivery_city=data.get('delivery_city'),
            delivery_notes=data.get('delivery_notes'),
            payment_method=data.get('payment_method')
        )
    except order_service.OrderServiceError as e:
        return error_response(e.message, e.status_code)
    
    return created_response({"order": order_schema.dump(order)}, "Order placed successfully")


@order_bp.route("/get", methods=["POST"])
@jwt_required()
def get_orders():
    """
    Get user's order history with pagination and optional status filter.
    
    Request body:
    {
        "status": "pending",  // optional - filter by status
        "page": 1,  // optional
        "per_page": 20  // optional
    }
    
    Response:
    {
        "orders": [...],
        "total": 100,
        "page": 1,
        "per_page": 20,
        "pages": 5
    }
    """
    data = request.get_json() or {}
    
    user = get_current_user()
    user_id = user.id
    
    page = data.get('page', 1)
    per_page = data.get('per_page', 20)
    status = data.get('status')
    
    try:
        pagination = order_service.get_user_orders(
            user_id=user_id,
            status=status,
            page=page,
            per_page=per_page
        )
    except order_service.OrderServiceError as e:
        return error_response(e.message, e.status_code)
    
    return paginated_response(
        orders_schema.dump(pagination.items),
        pagination.total,
        pagination.page,
        pagination.per_page,
        pagination.pages
    )


@order_bp.route("/single", methods=["POST"])
@jwt_required()
def get_single_order():
    """
    Get single order details.
    
    Request body:
    {
        "order_id": 123
    }
    
    Response:
    {
        "order": { ... }
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    order_id = data.get('order_id')
    if not order_id:
        return error_response("order_id required", 400)
    
    user = get_current_user()
    
    try:
        order = order_service.get_order_by_id(order_id, user_id=user.id)
    except order_service.OrderServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response({"order": order_schema.dump(order)})


@order_bp.route("/cancel", methods=["POST"])
@jwt_required()
def cancel_order():
    """
    Cancel an order (customer action).
    
    Request body:
    {
        "order_id": 123
    }
    
    Response:
    {
        "order": { ... },
        "message": "Order cancelled successfully"
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    order_id = data.get('order_id')
    if not order_id:
        return error_response("order_id required", 400)
    
    user = get_current_user()
    
    try:
        order = order_service.cancel_order(order_id, user.id)
    except order_service.OrderServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response({"order": order_schema.dump(order)}, "Order cancelled successfully")


@order_bp.route("/remove", methods=["POST"])
@jwt_required()
def remove_order_item():
    """
    Legacy endpoint for order removal - kept for compatibility.
    
    Request body:
    {
        "payload": "order_id_string"  // weird legacy format
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    order_id = data.get('payload')
    if not order_id:
        return error_response("payload (order_id) required", 400)
    
    return success_response(message="Order removed from history")


@order_bp.route("/validate-promo", methods=["GET"])
@jwt_required()
def validate_promo():
    """
    Validate a promo code (called before checkout).
    
    Query string:
    ?code=FIRST10
    
    Response:
    {
        "is_valid": true,
        "discount_rate": 0.10,
        "message": "10% off your first order"
    }
    """
    code = request.args.get('code', '')
    
    result = order_service.validate_promo_code(code)
    
    return success_response(result)
