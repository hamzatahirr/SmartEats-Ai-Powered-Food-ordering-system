"""
Recommendation Service

Manages recommendation caching, freshness, and refresh logic.
"""

import logging
from datetime import datetime, timedelta
from app.extensions import db
from app.models import MenuItem, Recommendation, User, UserActivity

logger = logging.getLogger(__name__)

# Freshness window - recommendations stale after this time
FRESHNESS_WINDOW_HOURS = 24
MIN_ORDERS_FOR_COLLAB = 3


def _clip_score_for_db(score: float) -> float:
    """Recommendation.score must satisfy 0–100 (DB check constraint)."""
    return max(0.0, min(100.0, float(score)))


def decide_recommendation_strategy(user_id):
    """
    Decide which recommendation strategy to use based on user data.
    
    Args:
        user_id: User ID
        
    Returns:
        str: 'collaborative' or 'cold_start'
    """
    from app.models import Order
    
    delivered_orders = Order.query.filter_by(
        user_id=user_id,
        status='delivered'
    ).count()
    
    if delivered_orders >= MIN_ORDERS_FOR_COLLAB:
        return 'collaborative'
    else:
        return 'cold_start'


def refresh_recommendations(user_id, count=10):
    """
    Refresh recommendations for a user.
    
    Decides which prediction strategy to use, generates predictions,
    deletes old recommendations, and inserts new ones.
    
    Args:
        user_id: User ID
        count: Number of recommendations to generate
        
    Returns:
        list: New recommendation dicts
    """
    from app.ml.predict import get_personalized_recommendations
    from app.ml.train import get_latest_model_info

    # Decide strategy
    strategy = decide_recommendation_strategy(user_id)

    # Generate predictions
    predictions = get_personalized_recommendations(user_id, count)

    meta = get_latest_model_info() or {}
    model_version = meta.get("model_version")

    # Delete existing recommendations
    Recommendation.query.filter_by(user_id=user_id).delete()

    # Insert new recommendations
    recommendations = []
    for pred in predictions:
        rec = Recommendation(
            user_id=user_id,
            menu_item_id=pred["menu_item_id"],
            score=_clip_score_for_db(pred["score"]),
            rank=pred["rank"],
            reason=pred["reason"],
            strategy=strategy,
            model_version=model_version,
            generated_at=datetime.utcnow(),
        )
        db.session.add(rec)
        recommendations.append(rec)
    
    db.session.commit()
    
    return predictions


def get_cached_recommendations(user_id, count=10):
    """
    Get cached recommendations for a user.
    
    Checks freshness - if stale, calls refresh first.
    Marks recommendations as shown.
    
    Args:
        user_id: User ID
        count: Number of recommendations to return
        
    Returns:
        list: Recommendation objects with nested MenuItem data
    """
    count = min(count, 20)
    
    # Check existing recommendations
    existing = Recommendation.query.filter_by(user_id=user_id).order_by(
        Recommendation.rank
    ).all()
    
    needs_refresh = True
    
    if existing:
        # Check freshness
        latest = max(rec.generated_at for rec in existing if rec.generated_at)
        if latest:
            freshness_cutoff = datetime.utcnow() - timedelta(hours=FRESHNESS_WINDOW_HOURS)
            if latest > freshness_cutoff:
                needs_refresh = False
    
    if needs_refresh:
        refresh_recommendations(user_id, count)
        existing = Recommendation.query.filter_by(user_id=user_id).order_by(
            Recommendation.rank
        ).all()
    
    # Mark as shown
    for rec in existing:
        rec.was_shown = True
    
    db.session.commit()
    
    return existing[:count]


def track_recommendation_click(user_id, menu_item_id):
    """
    Track that user clicked a recommendation.
    
    Updates was_clicked and logs activity event.
    
    Args:
        user_id: User ID
        menu_item_id: Menu item ID that was clicked
        
    Returns:
        bool: True if tracking successful
    """
    # Update recommendation row
    rec = Recommendation.query.filter_by(
        user_id=user_id,
        menu_item_id=menu_item_id
    ).first()
    
    if rec:
        rec.was_clicked = True
        db.session.commit()
    
    # Log activity
    try:
        activity = UserActivity(
            user_id=user_id,
            activity_type='recommendation_click',
            target_type='menu_item',
            target_id=menu_item_id
        )
        db.session.add(activity)
        db.session.commit()
    except Exception as e:
        logger.error(f"Failed to log recommendation click: {e}")
        pass
    
    return True


def invalidate_all_recommendations():
    """
    Invalidate all stored recommendations.
    
    Called after model retraining to force regeneration.
    """
    Recommendation.query.delete()
    db.session.commit()
    try:
        from app.ml.predict import clear_model_cache

        clear_model_cache()
    except Exception:  # noqa: BLE001 — optional ML import path
        pass


def get_trending(limit=10):
    """
    Get trending items based on recent orders.
    
    Args:
        limit: Number of items to return
        
    Returns:
        list: MenuItem objects
    """
    from app.ml.predict import get_trending_items
    
    items = get_trending_items(limit)
    
    return items
