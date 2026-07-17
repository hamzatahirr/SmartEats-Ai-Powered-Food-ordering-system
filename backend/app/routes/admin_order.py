from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.middleware.auth import admin_required, get_current_user
from app.services import order_service
from app.schemas import order_schema, orders_schema
from app.utils.response import success_response, error_response, paginated_response
from app.extensions import db

admin_order_bp = Blueprint("admin_order", __name__, url_prefix="")


@admin_order_bp.route("", methods=["GET", "POST"])
@jwt_required()
@admin_required
def get_admin_orders():
    """
    Get all orders for admin view with filters.
    
    Query params (GET) or body (POST):
    {
        "status": "pending",  // optional - filter by status
        "user_id": 123,       // optional - filter by user
        "date_from": "2024-01-01",  // optional - start date
        "date_to": "2024-12-31",    // optional - end date
        "page": 1,
        "per_page": 50
    }
    
    Response:
    {
        "orders": [...],
        "total": 100,
        "page": 1,
        "per_page": 50,
        "pages": 2
    }
    """
    # Support both GET query params and POST body
    if request.method == "POST":
        data = request.get_json() or {}
    else:
        data = request.args.to_dict()
    
    # Parse date strings to datetime
    from datetime import datetime
    
    filters = {}
    if data.get('status'):
        filters['status'] = data.get('status')
    if data.get('user_id'):
        filters['user_id'] = int(data.get('user_id'))
    if data.get('date_from'):
        filters['date_from'] = datetime.fromisoformat(data.get('date_from'))
    if data.get('date_to'):
        filters['date_to'] = datetime.fromisoformat(data.get('date_to'))
    
    page = int(data.get('page', 1))
    per_page = int(data.get('per_page', 50))
    
    try:
        pagination = order_service.get_admin_orders(
            filters=filters,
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


@admin_order_bp.route("/<int:order_id>/status", methods=["PUT"])
@jwt_required()
@admin_required
def update_order_status(order_id):
    """
    Update order status (admin action).
    
    Request body:
    {
        "status": "confirmed"  // new status
    }
    
    Valid transitions:
    - pending -> confirmed, cancelled
    - confirmed -> preparing, cancelled
    - preparing -> out_for_delivery, cancelled
    - out_for_delivery -> delivered
    - delivered -> (none)
    - cancelled -> (none)
    
    Response:
    {
        "order": { ... },
        "message": "Order status updated"
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    new_status = data.get('status')
    if not new_status:
        return error_response("status required", 400)
    
    user = get_current_user()
    admin_user_id = user.id
    
    try:
        order = order_service.update_order_status(
            order_id=order_id,
            new_status=new_status,
            admin_user_id=admin_user_id
        )
    except order_service.OrderServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response({
        "order": order_schema.dump(order),
        "message": "Order status updated"
    })


@admin_order_bp.route("/<int:order_id>", methods=["GET"])
@jwt_required()
@admin_required
def get_admin_order_detail(order_id):
    """
    Get single order detail for admin.
    
    Response:
    {
        "order": { ... }
    }
    """
    try:
        order = order_service.get_order_by_id(order_id, is_admin=True)
    except order_service.OrderServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response({"order": order_schema.dump(order)})
