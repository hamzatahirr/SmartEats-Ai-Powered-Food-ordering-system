from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.middleware.auth import get_current_user, admin_required
from app.services import recommendation_service
from app.schemas import recommendation_schema, recommendations_schema, menu_item_list_schema
from app.utils.response import success_response, error_response, created_response
from app.models import Recommendation, MenuItem
from app.extensions import db

recommendation_bp = Blueprint("recommendation", __name__)


@recommendation_bp.route("/personalised", methods=["GET"])
@jwt_required()
def get_personalised():
    """
    Get personalized recommendations for the current user.
    
    Query params:
    ?count=10  (optional, max 20)
    
    Returns list of recommendations with nested menu item data.
    """
    count = request.args.get('count', 10, type=int)
    count = min(count, 20)
    
    user = get_current_user()
    
    recs = recommendation_service.get_cached_recommendations(user.id, count)
    
    result = []
    for rec in recs:
        rec_data = recommendation_schema.dump(rec)
        menu_item = MenuItem.query.get(rec.menu_item_id)
        if menu_item:
            rec_data['menu_item'] = menu_item_list_schema.dump(menu_item)
        result.append(rec_data)
    
    return success_response({
        "recommendations": result,
        "count": len(result)
    })


@recommendation_bp.route("/trending", methods=["GET"])
def get_trending():
    """
    Get trending items based on recent orders.
    
    Public endpoint - no authentication required.
    
    Query params:
    ?limit=10  (optional)
    
    Returns list of trending menu items.
    """
    limit = request.args.get('limit', 10, type=int)
    
    items = recommendation_service.get_trending(limit)
    
    return success_response({
        "trending": menu_item_list_schema.dump(items, many=True),
        "count": len(items)
    })


@recommendation_bp.route("/click", methods=["POST"])
@jwt_required()
def track_click():
    """
    Track that user clicked a recommendation.
    
    Request body:
    {
        "menu_item_id": 123
    }
    
    Updates was_clicked and logs activity event.
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    menu_item_id = data.get('menu_item_id')
    if not menu_item_id:
        return error_response("menu_item_id required", 400)
    
    user = get_current_user()
    
    recommendation_service.track_recommendation_click(user.id, menu_item_id)
    
    return success_response(message="Click tracked")


@recommendation_bp.route("/refresh", methods=["POST"])
@jwt_required()
def refresh():
    """
    Force refresh recommendations for current user.
    
    Deletes old recommendations and generates new ones.
    """
    user = get_current_user()
    count = request.args.get('count', 10, type=int)
    
    predictions = recommendation_service.refresh_recommendations(user.id, count)
    
    return success_response({
        "recommendations": predictions,
        "message": "Recommendations refreshed"
    })
