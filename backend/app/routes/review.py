from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.middleware.auth import get_current_user, admin_required
from app.services import review_service
from app.schemas import review_schema, reviews_schema
from app.utils.response import success_response, error_response, created_response, paginated_response
from app.extensions import db

review_bp = Blueprint("review", __name__)


@review_bp.route("/submit", methods=["POST"])
@jwt_required()
def submit_review():
    """
    Submit a new review.
    
    Request body:
    {
        "menu_item_id": 1,
        "rating": 5,
        "title": "Great food!",  // optional
        "comment": "Loved it..."  // optional
    }
    
    Business rules:
    - User must have a delivered order containing this item
    - User cannot review the same item twice
    
    Response:
    {
        "review": { ... },
        "message": "Review submitted successfully"
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    menu_item_id = data.get('menu_item_id')
    rating = data.get('rating')
    
    if not menu_item_id:
        return error_response("menu_item_id required", 400)
    
    if not rating or rating < 1 or rating > 5:
        return error_response("rating must be between 1 and 5", 400)
    
    user = get_current_user()
    
    try:
        review = review_service.create_review(
            user_id=user.id,
            menu_item_id=menu_item_id,
            rating=rating,
            title=data.get('title'),
            comment=data.get('comment')
        )
    except review_service.ReviewServiceError as e:
        return error_response(e.message, e.status_code)
    
    return created_response({"review": review_schema.dump(review)}, "Review submitted successfully")


@review_bp.route("/item/<int:menu_item_id>", methods=["GET"])
def get_item_reviews(menu_item_id):
    """
    Get approved reviews for a menu item (public endpoint).
    
    Query params:
    ?page=1&per_page=10
    
    Response:
    {
        "reviews": [...],
        "total": 50,
        "page": 1,
        "per_page": 10,
        "pages": 5
    }
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    try:
        pagination = review_service.get_reviews_for_menu_item(
            menu_item_id=menu_item_id,
            page=page,
            per_page=per_page
        )
    except review_service.ReviewServiceError as e:
        return error_response(e.message, e.status_code)
    
    return paginated_response(
        reviews_schema.dump(pagination.items),
        pagination.total,
        pagination.page,
        pagination.per_page,
        pagination.pages
    )


@review_bp.route("/my-reviews", methods=["GET"])
@jwt_required()
def get_my_reviews():
    """
    Get current user's submitted reviews.
    
    Query params:
    ?page=1&per_page=20
    
    Response:
    {
        "reviews": [...],
        "total": 10,
        "page": 1,
        "per_page": 20,
        "pages": 1
    }
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    user = get_current_user()
    
    try:
        pagination = review_service.get_user_reviews(
            user_id=user.id,
            page=page,
            per_page=per_page
        )
    except review_service.ReviewServiceError as e:
        return error_response(e.message, e.status_code)
    
    return paginated_response(
        reviews_schema.dump(pagination.items),
        pagination.total,
        pagination.page,
        pagination.per_page,
        pagination.pages
    )


@review_bp.route("/can-review", methods=["GET"])
@jwt_required()
def can_review():
    """
    Check if current user can review a specific menu item.
    
    Query params:
    ?menu_item_id=123
    
    Response:
    {
        "can_review": true,
        "reason": "You can review this item"
    }
    """
    menu_item_id = request.args.get('menu_item_id', type=int)
    
    if not menu_item_id:
        return error_response("menu_item_id query parameter required", 400)
    
    user = get_current_user()
    
    result = review_service.can_user_review_menu_item(user.id, menu_item_id)
    
    return success_response(result)
