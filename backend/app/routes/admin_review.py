from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.middleware.auth import admin_required, get_current_user
from app.services import review_service
from app.schemas import review_schema, reviews_schema
from app.utils.response import success_response, error_response, paginated_response
from app.extensions import db

admin_review_bp = Blueprint("admin_review", __name__, url_prefix="/admin")


@admin_review_bp.route("/reviews", methods=["GET", "POST"])
@jwt_required()
@admin_required
def get_admin_reviews():
    """
    Get all reviews for admin with filters.
    
    Query params or body:
    {
        "is_flagged": true,   // optional - filter by flagged
        "is_approved": false, // optional - filter by approval
        "page": 1,
        "per_page": 50
    }
    
    Response:
    {
        "reviews": [...],
        "total": 100,
        "page": 1,
        "per_page": 50,
        "pages": 2
    }
    """
    if request.method == "POST":
        data = request.get_json() or {}
    else:
        data = request.args.to_dict()
    
    filters = {}
    if data.get('is_flagged') is not None:
        filters['is_flagged'] = data.get('is_flagged') in ('true', 'True', '1', 1, True)
    if data.get('is_approved') is not None:
        filters['is_approved'] = data.get('is_approved') in ('true', 'True', '1', 1, True)
    
    page = int(data.get('page', 1))
    per_page = int(data.get('per_page', 50))
    
    try:
        pagination = review_service.get_admin_reviews(
            filters=filters,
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


@admin_review_bp.route("/reviews/<int:review_id>/approve", methods=["PUT"])
@jwt_required()
@admin_required
def approve_review(review_id):
    """
    Approve a review (admin action).
    
    Sets is_approved=True, is_flagged=False, recalculates avg_rating.
    
    Response:
    {
        "review": { ... },
        "message": "Review approved"
    }
    """
    try:
        review = review_service.approve_review(review_id)
    except review_service.ReviewServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response({
        "review": review_schema.dump(review),
        "message": "Review approved"
    })


@admin_review_bp.route("/reviews/<int:review_id>/flag", methods=["PUT"])
@jwt_required()
@admin_required
def flag_review(review_id):
    """
    Flag a review (admin action).
    
    Sets is_flagged=True, is_approved=False, recalculates avg_rating.
    
    Response:
    {
        "review": { ... },
        "message": "Review flagged"
    }
    """
    try:
        review = review_service.flag_review(review_id)
    except review_service.ReviewServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response({
        "review": review_schema.dump(review),
        "message": "Review flagged"
    })


@admin_review_bp.route("/reviews/summary", methods=["GET"])
@jwt_required()
@admin_required
def get_review_summary():
    """
    Get aggregate statistics for admin dashboard.
    
    Response:
    {
        "total_reviews": 500,
        "average_rating": 4.2,
        "flagged_count": 5,
        "top_five": [
            {"id": 1, "name": "Burger", "avg_rating": 4.8, "total_orders": 150},
            ...
        ],
        "bottom_five": [
            {"id": 3, "name": "Salad", "avg_rating": 3.2, "total_orders": 20},
            ...
        ]
    }
    """
    try:
        summary = review_service.get_admin_review_summary()
    except review_service.ReviewServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response(summary)
