from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.middleware.auth import admin_required, get_current_user
from app.services import admin_service
from app.utils.response import success_response, error_response, paginated_response, not_found_response
from app.models import User, Order, AdminLog, MenuItem
from app.extensions import db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard", methods=["GET"])
@jwt_required()
@admin_required
def get_dashboard():
    """
    Get comprehensive dashboard statistics.
    
    Returns:
    {
        "overview": { ... },
        "revenue_chart": [...],
        "orders_by_status": [...],
        "top_items": [...],
        "category_breakdown": [...],
        "recent_orders": [...],
        "model_status": {...}
    }
    """
    stats = admin_service.get_dashboard_statistics()
    return success_response(stats)


@admin_bp.route("/users", methods=["GET"])
@jwt_required()
@admin_required
def get_users():
    """
    Get paginated user list with filtering.
    
    Query params:
    ?page=1&per_page=50&search=john&role=admin&is_active=true
    
    Response:
    {
        "users": [...],
        "total": 100,
        "page": 1,
        "per_page": 50,
        "pages": 2
    }
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    search = request.args.get('search')
    role = request.args.get('role')
    
    is_active = None
    if request.args.get('is_active'):
        is_active = request.args.get('is_active') in ('true', 'True', '1', 1, True)
    
    pagination = admin_service.get_users_list(
        page=page,
        per_page=per_page,
        search=search,
        role=role,
        is_active=is_active
    )
    
    users_list = []
    for user in pagination.items:
        user_dict = user.to_dict()
        
        orders = Order.query.filter_by(user_id=user.id, status='delivered').all()
        user_dict['order_count'] = len(orders)
        user_dict['total_spent'] = round(sum(o.total_amount for o in orders), 2)
        
        users_list.append(user_dict)
    
    return paginated_response(
        users_list,
        pagination.total,
        pagination.page,
        pagination.per_page,
        pagination.pages
    )


@admin_bp.route("/users/<int:user_id>", methods=["GET"])
@jwt_required()
@admin_required
def get_user_detail(user_id):
    """
    Get full user profile for admin inspection.
    
    Response:
    {
        "user": {...},
        "preferences": {...},
        "stats": {...},
        "recent_orders": [...]
    }
    """
    data = admin_service.get_user_with_stats(user_id)
    
    if not data:
        return not_found_response("User not found")
    
    return success_response(data)


@admin_bp.route("/users/<int:user_id>/toggle-active", methods=["POST"])
@jwt_required()
@admin_required
def toggle_user_active(user_id):
    """
    Toggle user's is_active flag.
    
    Response:
    {
        "user": {...},
        "message": "User active status updated"
    }
    """
    from app.middleware.auth import get_current_user
    current_user = get_current_user()
    
    from app.models import AdminLog
    
    try:
        user = admin_service.toggle_user_active(user_id)
    except ValueError as e:
        return error_response(str(e), 400)
    
    latest_log = AdminLog.query.filter_by(
        target_type='user',
        target_id=user_id,
        action='user_toggle_active'
    ).order_by(AdminLog.created_at.desc()).first()
    
    if latest_log:
        latest_log.admin_id = current_user.id
        db.session.commit()
    
    return success_response({
        "user": user,
        "message": "User active status updated"
    })


@admin_bp.route("/menu/analytics", methods=["GET"])
@jwt_required()
@admin_required
def get_menu_analytics():
    """
    Get per-item analytics for menu management.
    
    Response:
    {
        "items": [
            {
                "id": 1,
                "name": "...",
                "total_orders": 150,
                "revenue": 22500,
                "avg_rating": 4.5,
                "review_count": 30,
                "rec_shown": 500,
                "rec_clicked": 50,
                "ctr": 10.0
            },
            ...
        ]
    }
    """
    analytics = admin_service.get_menu_analytics()
    return success_response({"items": analytics})


@admin_bp.route("/menu/items", methods=["GET"])
@jwt_required()
@admin_required
def get_all_menu_items():
    """
    Get all menu items for admin management (including unavailable items).
    
    Query params:
    ?page=1&per_page=50&search=burger
    
    Response:
    {
        "data": [...],
        "total": 100,
        "page": 1,
        "per_page": 50,
        "total_pages": 2
    }
    """
    from app.schemas import paginate, menu_item_list_schema
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    search = request.args.get('search')
    
    query = MenuItem.query
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            db.or_(
                MenuItem.name.ilike(search_term),
                MenuItem.description.ilike(search_term)
            )
        )
    
    query = query.order_by(MenuItem.id.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    result = paginate(pagination, menu_item_list_schema)
    
    return paginated_response(
        result["items"],
        result["total"],
        result["page"],
        result["per_page"],
        result["total_pages"]
    )


@admin_bp.route("/recommendations/analytics", methods=["GET"])
@jwt_required()
@admin_required
def get_recommendation_analytics():
    """
    Get aggregate recommendation performance metrics.
    
    Response:
    {
        "total_shown": 1000,
        "total_clicked": 150,
        "total_ordered": 45,
        "click_through_rate": 15.0,
        "conversion_rate": 30.0,
        "model_version": "1.0.0"
    }
    """
    analytics = admin_service.get_recommendation_analytics()
    return success_response(analytics)


@admin_bp.route("/logs", methods=["GET"])
@jwt_required()
@admin_required
def get_logs():
    """
    Get paginated admin logs.
    
    Query params:
    ?page=1&per_page=50&admin_id=1&action=user_toggle_active
    
    Response:
    {
        "logs": [...],
        "total": 100,
        "page": 1,
        "per_page": 50,
        "pages": 2
    }
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    admin_id = request.args.get('admin_id', type=int)
    action = request.args.get('action')
    
    pagination = admin_service.get_admin_logs(
        page=page,
        per_page=per_page,
        admin_id=admin_id,
        action=action
    )
    
    logs_list = []
    for log in pagination.items:
        log_dict = log.to_dict()
        
        if log.admin_id:
            admin_user = User.query.get(log.admin_id)
            log_dict['admin_email'] = admin_user.email if admin_user else 'Unknown'
        
        logs_list.append(log_dict)
    
    return paginated_response(
        logs_list,
        pagination.total,
        pagination.page,
        pagination.per_page,
        pagination.pages
    )


@admin_bp.route("/activity-feed", methods=["GET"])
@jwt_required()
@admin_required
def get_activity_feed():
    """
    Get recent activity across all users for monitoring.
    
    Query params:
    ?limit=100
    
    Response:
    {
        "activities": [
            {
                "id": 1,
                "user_email": "user@example.com",
                "activity_type": "order_placed",
                "target_type": "menu_item",
                "target_id": 5,
                "created_at": "..."
            },
            ...
        ]
    }
    """
    limit = request.args.get('limit', 100, type=int)
    limit = min(limit, 500)
    
    activities = admin_service.get_activity_feed(limit)
    return success_response({"activities": activities})
