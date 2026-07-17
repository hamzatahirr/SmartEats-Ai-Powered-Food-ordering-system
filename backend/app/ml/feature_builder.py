"""
ML Feature Builder for Recommendation System

Builds:
1. User-item interaction matrix for collaborative filtering
2. Menu item feature vectors for content-based similarity
3. User preference vectors for cold start recommendations
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from app.extensions import db
from app.models import User, MenuItem, Category, UserActivity, Order, UserPreference


# Signal weights for interaction matrix
INTERACTION_WEIGHTS = {
    'delivered_order': 5.0,       # Highest - real completed purchases
    'add_to_cart': 3.0,           # Medium - strong intent
    'recommendation_click': 3.0,  # Medium - engaged with recommendation
    'recommendation_order': 10.0, # Highest - conversion from rec
    'item_view': 1.0,             # Low - passive browsing
    # Search is logged without per-item target_id (see menu routes); not folded into matrix.
    'search': 1.5,
}


def _user_activity_base_query(only_active_customers: bool):
    q = db.session.query(UserActivity).join(User, UserActivity.user_id == User.id)
    if only_active_customers:
        q = q.filter(User.role == 'customer', User.is_active.is_(True))
    return q


def _delivered_orders_query(only_active_customers: bool):
    q = db.session.query(Order).join(User, Order.user_id == User.id).filter(Order.status == 'delivered')
    if only_active_customers:
        q = q.filter(User.role == 'customer', User.is_active.is_(True))
    return q


def collect_interaction_events(only_active_customers: bool = True):
    """
    Long-format interaction events before aggregation.

    Each row is one signal instance for (user_id, menu_item_id). Admin users and
    inactive accounts are skipped when only_active_customers is True (default).

    Note: ``search`` activities are not included because the API logs them
    without a menu_item target_id (query-only event).

    Returns:
        pandas.DataFrame with columns: user_id, menu_item_id, signal, weight
        (empty frame with those columns if no events).
    """
    interactions: list[dict] = []

    for order in _delivered_orders_query(only_active_customers).all():
        for item in order.order_items:
            interactions.append(
                {
                    'user_id': order.user_id,
                    'menu_item_id': item.menu_item_id,
                    'signal': 'delivered_order',
                    'weight': INTERACTION_WEIGHTS['delivered_order'],
                }
            )

    activity_specs = [
        ('add_to_cart', 'add_to_cart'),
        ('item_view', 'item_view'),
        ('recommendation_click', 'recommendation_click'),
        ('recommendation_order', 'recommendation_order'),
    ]

    for activity_type, signal_key in activity_specs:
        events = (
            _user_activity_base_query(only_active_customers)
            .filter(
                UserActivity.activity_type == activity_type,
                UserActivity.target_type == 'menu_item',
                UserActivity.target_id.isnot(None),
            )
            .all()
        )
        w = INTERACTION_WEIGHTS[signal_key]
        for event in events:
            interactions.append(
                {
                    'user_id': event.user_id,
                    'menu_item_id': event.target_id,
                    'signal': signal_key,
                    'weight': w,
                }
            )

    cols = ['user_id', 'menu_item_id', 'signal', 'weight']
    if not interactions:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(interactions)


def aggregate_interaction_events(events_df: pd.DataFrame, how: str = 'sum') -> pd.DataFrame:
    """
    Aggregate long-format events to one score per (user_id, menu_item_id).

    Args:
        events_df: Output of collect_interaction_events()
        how: 'sum' (default, repeated views/clicks accumulate) or 'max'
            (cap contribution per signal type at one weight per pair — first
            max per signal then sum across signals).

    Returns:
        DataFrame: user_id, menu_item_id, interaction_score
    """
    if how not in ('sum', 'max'):
        raise ValueError("how must be 'sum' or 'max'")

    out_cols = ['user_id', 'menu_item_id', 'interaction_score']
    if events_df is None or events_df.empty:
        return pd.DataFrame(columns=out_cols)

    if how == 'sum':
        aggregated = (
            events_df.groupby(['user_id', 'menu_item_id'], as_index=False)['weight']
            .sum()
            .rename(columns={'weight': 'interaction_score'})
        )
        return aggregated

    # max: per (user, item, signal) take max weight (one "hit" per signal type), then sum signals
    per_signal = events_df.groupby(
        ['user_id', 'menu_item_id', 'signal'], as_index=False
    )['weight'].max()
    aggregated = (
        per_signal.groupby(['user_id', 'menu_item_id'], as_index=False)['weight']
        .sum()
        .rename(columns={'weight': 'interaction_score'})
    )
    return aggregated


def build_interaction_matrix(aggregate: str = 'sum', only_active_customers: bool = True):
    """
    Build user-item interaction matrix from multiple signals.

    Signals and weights (see INTERACTION_WEIGHTS):
    - Delivered orders: 5.0 (real purchases)
    - Add to cart: 3.0 (strong intent)
    - Item views: 1.0 (passive browsing)
    - Recommendation clicks: 3.0 (engaged with recs)
    - Recommendation to order: 10.0 (conversion)

    Args:
        aggregate: 'sum' (default) or 'max' — see aggregate_interaction_events.
        only_active_customers: If True, exclude admin and inactive users (recommended).

    Returns:
        pandas DataFrame with columns: user_id, menu_item_id, interaction_score
    """
    events = collect_interaction_events(only_active_customers=only_active_customers)
    return aggregate_interaction_events(events, how=aggregate)


def build_item_feature_matrix():
    """
    Build feature matrix for each menu item.
    
    Features:
    - Dietary flags (vegetarian, vegan, halal, gluten_free): 0/1
    - Spice level: scaled 0-1
    - Price: scaled 0-1 relative to max price
    - Average rating: scaled 0-1
    - Category: one-hot encoded
    
    Returns:
        pandas DataFrame with menu_item_id as index and feature columns
    """
    # Get all categories for encoding
    categories = Category.query.filter_by(is_active=True).all()
    category_names = [c.name for c in categories]
    
    # Get all available menu items
    items = MenuItem.query.filter_by(is_available=True).all()
    
    if not items:
        return pd.DataFrame()
    
    # Get max price for scaling
    max_price = max(item.price for item in items)
    
    features = []
    
    for item in items:
        feature = {
            'menu_item_id': item.id,
            'vegetarian': 1 if item.vegetarian else 0,
            'vegan': 1 if item.vegan else 0,
            'halal': 1 if item.halal else 0,
            'gluten_free': 1 if item.gluten_free else 0,
            'spice_level': (item.spice_level or 1) / 5.0,  # Scale 1-5 to 0-1
            'price_normalized': item.price / max_price if max_price > 0 else 0,
            'rating_normalized': (item.avg_rating or 0) / 5.0,  # Scale 0-5 to 0-1
        }
        
        # One-hot encode category
        for cat in category_names:
            feature[f'category_{cat}'] = 1 if item.category and item.category.name == cat else 0
        
        features.append(feature)
    
    df = pd.DataFrame(features)
    df = df.set_index('menu_item_id')
    
    return df


def build_user_preference_vector(user_id):
    """
    Build a preference vector for a user from their UserPreference.
    
    Produces same dimensionality as item feature matrix for cosine similarity.
    
    Args:
        user_id: User ID
        
    Returns:
        numpy array representing user's preference vector
    """
    user = User.query.get(user_id)
    if not user or not user.preferences:
        return None
    
    prefs = user.preferences
    
    # Get categories for encoding
    categories = Category.query.filter_by(is_active=True).all()
    category_names = [c.name for c in categories]
    
    # Get max price for scaling
    max_price = db.session.query(db.func.max(MenuItem.price)).scalar() or 100
    
    # Build preference vector
    vector = {
        'vegetarian': 1 if prefs.vegetarian else 0,
        'vegan': 1 if prefs.vegan else 0,
        'halal': 1 if prefs.halal else 0,
        'gluten_free': 1 if prefs.gluten_free else 0,
        'spice_preference': (prefs.spice_tolerance or 3) / 5.0,
        'budget_normalized': (
            (prefs.budget_max or 500) / max_price if max_price > 0 else 0.5
        ),
    }
    
    # Add category preferences
    preferred_cuisines = prefs.preferred_cuisines or []
    for cat in category_names:
        vector[f'category_{cat}'] = 1 if cat in preferred_cuisines else 0
    
    return vector


def get_user_interaction_count(user_id):
    """
    Get count of user interactions for deciding recommendation strategy.
    
    Args:
        user_id: User ID
        
    Returns:
        int: Number of delivered orders
    """
    count = Order.query.filter_by(
        user_id=user_id,
        status='delivered'
    ).count()
    
    return count


def get_user_allergen_flags(user_id):
    """
    Get list of allergens to exclude for a user.
    
    Args:
        user_id: User ID
        
    Returns:
        list: List of allergen strings from user preferences
    """
    user = User.query.get(user_id)
    if not user or not user.preferences:
        return []
    
    # UserPreference may have allergens field
    prefs = user.preferences
    allergens = []
    
    # Check for allergen fields (based on model)
    if hasattr(prefs, 'allergens') and prefs.allergens:
        allergens = prefs.allergens
    
    return allergens
