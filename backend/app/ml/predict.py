"""
ML Prediction Module for Recommendation System

Loads trained SVD model and generates predictions.
Handles both collaborative filtering and cold-start content-based recommendations.
"""

import os
import pickle
import json
import numpy as np

from app.extensions import db
from app.models import User, MenuItem, Order, OrderItem

# Cached model
_cached_model = None
_cached_metadata = None

# Minimum orders for collaborative filtering
MIN_ORDERS_FOR_COLLAB = 3


def load_model():
    """
    Load the latest trained SVD model from disk.
    
    Uses module-level caching so subsequent calls don't reload.
    
    Returns:
        tuple: (model, metadata) or (None, None) if no model
    """
    global _cached_model, _cached_metadata
    
    if _cached_model is not None:
        return _cached_model, _cached_metadata
    
    from app.ml.train import MODELS_DIR
    
    latest_path = os.path.join(MODELS_DIR, 'latest.json')
    
    if not os.path.exists(latest_path):
        _cached_model = None
        _cached_metadata = None
        return None, None
    
    with open(latest_path, 'r') as f:
        latest = json.load(f)
    
    # Load model
    model_path = os.path.join(MODELS_DIR, latest.get('model_file', ''))
    if os.path.exists(model_path):
        with open(model_path, 'rb') as f:
            _cached_model = pickle.load(f)
    
    # Load metadata
    metadata_path = os.path.join(MODELS_DIR, latest.get('metadata_file', ''))
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r') as f:
            _cached_metadata = json.load(f)
    
    return _cached_model, _cached_metadata


def clear_model_cache():
    """Drop in-process SVD weights so the next request reloads from latest.json."""
    global _cached_model, _cached_metadata
    _cached_model = None
    _cached_metadata = None


def get_personalized_recommendations(user_id, count=10, contextual_filters=None):
    """
    Generate personalized recommendations for a user.
    
    Uses collaborative filtering if user has enough order history,
    otherwise falls back to cold-start content-based recommendations.
    
    Args:
        user_id: User ID
        count: Number of recommendations to return (max 20)
        contextual_filters: Optional dictionary of current slot constraints (e.g. cuisine, dietary, mood)
        
    Returns:
        list: List of recommendation dicts with id, score, rank, reason
    """
    from app.models import MenuItem, Order
    
    count = min(count, 20)
    
    # Check user's order history
    delivered_orders = Order.query.filter_by(
        user_id=user_id,
        status='delivered'
    ).count()
    
    if delivered_orders >= MIN_ORDERS_FOR_COLLAB:
        return _collaborative_recommendations(user_id, count, contextual_filters)
    else:
        return _cold_start_recommendations(user_id, count, contextual_filters)


def _collaborative_recommendations(user_id, count, contextual_filters=None):
    """
    Collaborative filtering recommendations using SVD model.
    
    Args:
        user_id: User ID
        count: Number of recommendations
        
    Returns:
        list: Recommendation dicts
    """
    from app.models import MenuItem, OrderItem, UserPreference
    from app.ml.feature_builder import get_user_allergen_flags
    
    model, metadata = load_model()
    
    if model is None:
        # Fall back to cold start
        return _cold_start_recommendations(user_id, count, contextual_filters)
    
    # Get all available menu items
    all_items = MenuItem.query.filter_by(is_available=True).all()
    item_ids = [item.id for item in all_items]
    
    # Get items user has already ordered (exclude repeats unless allowed)
    ordered_items = db.session.query(OrderItem.menu_item_id).join(Order).filter(
        Order.user_id == user_id,
        Order.status == 'delivered'
    ).distinct().all()
    ordered_item_ids = [o[0] for o in ordered_items]
    
    # Get user's allergen flags
    allergen_flags = get_user_allergen_flags(user_id)
    
    # Get user's preferences for allergen filtering
    user = User.query.get(user_id)
    exclude_items = set()
    
    if user and user.preferences:
        prefs = user.preferences
        for item in all_items:
            # Filter by dietary restrictions
            if prefs.vegetarian and not item.vegetarian:
                exclude_items.add(item.id)
            if prefs.vegan and not item.vegan:
                exclude_items.add(item.id)
            if prefs.halal and not item.halal:
                exclude_items.add(item.id)
            if prefs.gluten_free and not item.gluten_free:
                exclude_items.add(item.id)
                
    # Apply contextual filters from chatbot (e.g., {"cuisine": "Mexican", "dietary": "Vegan", "mood": "Spicy"})
    if contextual_filters:
        for item in all_items:
            # Skip if already excluded
            if item.id in exclude_items:
                continue
                
            cuisine = contextual_filters.get("cuisine")
            if cuisine and item.cuisine_tag and cuisine.lower() not in item.cuisine_tag.lower():
                exclude_items.add(item.id)
                
            dietary = contextual_filters.get("dietary")
            if dietary:
                d_lower = dietary.lower()
                if d_lower == "vegan" and not item.vegan:
                    exclude_items.add(item.id)
                elif d_lower == "vegetarian" and not item.vegetarian:
                    exclude_items.add(item.id)
                elif d_lower == "halal" and not item.halal:
                    exclude_items.add(item.id)
                elif d_lower == "gluten free" and not item.gluten_free:
                    exclude_items.add(item.id)
            
            mood = contextual_filters.get("mood")
            if mood:
                m_lower = mood.lower()
                if m_lower == "spicy" and item.spice_level < 3:
                    exclude_items.add(item.id)
                elif m_lower == "light" and item.calories and item.calories > 500:
                    exclude_items.add(item.id)
    
    # Generate predictions for each candidate
    recommendations = []
    
    for item_id in item_ids:
        if item_id in exclude_items:
            continue
        
        # Get predicted score
        pred = model.predict(user_id, item_id)
        score = pred.est
        
        # Get menu item for reason generation
        item = next((i for i in all_items if i.id == item_id), None)
        if not item:
            continue
        
        # Generate reason
        reason = _generate_reason(item, user)
        
        recommendations.append({
            'menu_item_id': item_id,
            'score': float(score),
            'reason': reason
        })
    
    # Sort by score descending
    recommendations.sort(key=lambda x: x['score'], reverse=True)
    
    # Add rank
    for i, rec in enumerate(recommendations[:count]):
        rec['rank'] = i + 1
    
    return recommendations[:count]


def _generate_reason(item, user):
    """
    Generate human-readable reason for recommendation.
    
    Args:
        item: MenuItem object
        user: User object
        
    Returns:
        str: Reason text
    """
    reasons = []
    
    # Check if matches dietary preferences
    if user and user.preferences:
        prefs = user.preferences
        if prefs.vegetarian and item.vegetarian:
            reasons.append("Matches your vegetarian preference")
        if prefs.vegan and item.vegan:
            reasons.append("Matches your vegan preference")
        if prefs.halal and item.halal:
            reasons.append("Halal certified")
        if prefs.gluten_free and item.gluten_free:
            reasons.append("Gluten-free option")
    
    # Check if highly rated
    if item.avg_rating and item.avg_rating >= 4.0:
        reasons.append(f"High rating ({item.avg_rating:.1f} stars)")
    
    # Check if popular
    if item.total_orders and item.total_orders >= 50:
        reasons.append("Popular choice")
    
    # Default reason
    if not reasons:
        if item.avg_rating and item.avg_rating >= 3.5:
            reasons.append("Recommended for you")
        else:
            reasons.append("Trending now")
    
    return reasons[0]  # Return first/best reason


def _cold_start_recommendations(user_id, count, contextual_filters=None):
    """
    Content-based cold start recommendations for new users.
    
    Uses user's stated preferences to filter and rank items.
    
    Args:
        user_id: User ID
        count: Number of recommendations
        
    Returns:
        list: Recommendation dicts
    """
    from app.models import MenuItem, User
    
    user = User.query.get(user_id) if user_id else None
    
    # Build base query for available items
    query = MenuItem.query.filter_by(is_available=True)
    
    if user and user.preferences:
        prefs = user.preferences
        
        if prefs.vegetarian:
            query = query.filter_by(vegetarian=True)
        if prefs.vegan:
            query = query.filter_by(vegan=True)
        if prefs.halal:
            query = query.filter_by(halal=True)
        if prefs.gluten_free:
            query = query.filter_by(gluten_free=True)
            
    # Apply contextual filters from chatbot
    if contextual_filters:
        cuisine = contextual_filters.get("cuisine")
        if cuisine:
            # SQLAlchemy ILIKE for case-insensitive match
            query = query.filter(MenuItem.cuisine_tag.ilike(f"%{cuisine}%"))
            
        dietary = contextual_filters.get("dietary")
        if dietary:
            d_lower = dietary.lower()
            if d_lower == "vegan":
                query = query.filter_by(vegan=True)
            elif d_lower == "vegetarian":
                query = query.filter_by(vegetarian=True)
            elif d_lower == "halal":
                query = query.filter_by(halal=True)
            elif d_lower == "gluten free":
                query = query.filter_by(gluten_free=True)
                
        mood = contextual_filters.get("mood")
        if mood:
            m_lower = mood.lower()
            if m_lower == "spicy":
                query = query.filter(MenuItem.spice_level >= 3)
            elif m_lower == "light":
                query = query.filter(MenuItem.calories <= 500)
        
        # Apply budget filter if set
        if prefs.budget_max:
            query = query.filter(MenuItem.price <= prefs.budget_max)
        if prefs.budget_min:
            query = query.filter(MenuItem.price >= prefs.budget_min)
    
    # Sort by rating and popularity
    items = query.order_by(
        MenuItem.avg_rating.desc(),
        MenuItem.total_orders.desc()
    ).limit(count).all()
    
    # Build recommendations with reasons
    recommendations = []
    
    for i, item in enumerate(items):
        reason = _generate_reason(item, user)
        
        recommendations.append({
            'menu_item_id': item.id,
            'score': float(item.avg_rating or 0),
            'rank': i + 1,
            'reason': reason
        })
    
    return recommendations


def get_trending_items(count=10):
    """
    Get trending items based on recent order data.
    
    Aggregates orders from the last 7 days.
    
    Args:
        count: Number of items to return
        
    Returns:
        list: MenuItem dicts sorted by recent orders
    """
    from datetime import datetime, timedelta
    from sqlalchemy import func
    from app.models import MenuItem, Order, OrderItem

    seven_days_ago = datetime.utcnow() - timedelta(days=7)

    # Get items ordered in last 7 days
    trending = db.session.query(
        OrderItem.menu_item_id,
        func.count(OrderItem.id).label('order_count')
    ).join(Order).filter(
        Order.status == 'delivered',
        Order.ordered_at >= seven_days_ago
    ).group_by(
        OrderItem.menu_item_id
    ).order_by(
        func.count(OrderItem.id).desc()
    ).limit(count).all()
    
    # Get full menu items
    item_ids = [t[0] for t in trending]
    items = MenuItem.query.filter(
        MenuItem.id.in_(item_ids),
        MenuItem.is_available == True
    ).all()
    
    # Maintain order from trending query
    items_dict = {item.id: item for item in items}
    result = []
    
    for item_id in item_ids:
        if item_id in items_dict:
            result.append(items_dict[item_id])
    
    return result[:count]
