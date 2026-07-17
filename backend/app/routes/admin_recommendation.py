from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.middleware.auth import admin_required
from app.services import recommendation_service
from app.utils.response import success_response, error_response
from app.models import AdminLog, UserActivity
from app.extensions import db
from app.services import admin_service

admin_recommendation_bp = Blueprint("admin_recommendation", __name__, url_prefix="/admin")


@admin_recommendation_bp.route("/recommendations/retrain", methods=["POST"])
@jwt_required()
@admin_required
def retrain_model():
    """
    Retrain the recommendation model.
    
    Admin only endpoint.
    """
    try:
        from app.ml import train
        from app.ml.feature_builder import build_interaction_matrix
    except ImportError as e:
        return error_response("ML dependencies not available", 500)
    
    try:
        interaction_df = build_interaction_matrix()
        
        metadata = train.train_model(interaction_df)
        
        recommendation_service.invalidate_all_recommendations()
        
        from app.middleware.auth import get_current_user
        current_user = get_current_user()
        
        admin_log = AdminLog(
            admin_id=current_user.id,
            action='recommendation_model_retrain',
            target_type='model',
            target_id=None,
            details=f"Model retrained. RMSE: {metadata.get('rmse')}, MAE: {metadata.get('mae')}"
        )
        db.session.add(admin_log)
        db.session.commit()
        
        return success_response({
            "message": "Model retrained successfully",
            "metadata": metadata
        })
        
    except ValueError as e:
        return error_response(str(e), 400)
    except Exception as e:
        return error_response(f"Training failed: {str(e)}", 500)


@admin_recommendation_bp.route("/recommendations/status", methods=["GET"])
@jwt_required()
@admin_required
def get_model_status():
    """
    Get status of the recommendation model.
    """
    try:
        from app.ml import train
        metadata = train.get_latest_model_info()
    except ImportError:
        metadata = None
    
    if metadata:
        analytics = admin_service.get_recommendation_analytics()
        activity_count = UserActivity.query.count()
        return success_response(
            {
                "exists": True,
                "model_version": metadata.get("model_version"),
                "training_timestamp": metadata.get("training_timestamp"),
                "rmse": metadata.get("rmse"),
                "mae": metadata.get("mae"),
                "num_users": metadata.get("num_users"),
                "num_items": metadata.get("num_items"),
                "num_interactions": metadata.get("num_interactions"),
                "lr_all": metadata.get("lr_all"),
                "reg_all": metadata.get("reg_all"),
                "activity_count": activity_count,
                "total_shown": analytics.get("total_shown"),
                "total_clicked": analytics.get("total_clicked"),
                "total_ordered": analytics.get("total_ordered"),
                "click_through_rate": analytics.get("click_through_rate"),
                "conversion_rate": analytics.get("conversion_rate"),
            }
        )
    else:
        return success_response({
            "exists": False,
            "message": "No trained model found"
        })
