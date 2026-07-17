import logging
import json
from datetime import datetime
from sqlalchemy import func, desc
from app.extensions import db
from app.models import UserActivity, Order, OrderItem, Review, MenuItem, Category, UserPreference

logger = logging.getLogger(__name__)


def log_activity(user_id, activity_type, target_type=None, target_id=None, 
                 session_id=None, metadata=None, request=None):
    """
    Log a user activity event.
    
    This function is designed to NEVER crash the main request.
    All exceptions are silently swallowed and logged to the application logger.
    Activity logging is best-effort - a failed log should never cause
    a successful order placement to return an error.
    
    Args:
        user_id: User ID (required)
        activity_type: Type of activity (required)
        target_type: Optional target type (category, menu_item, etc.)
        target_id: Optional target ID
        session_id: Optional session ID (for guest tracking)
        metadata: Optional dictionary to store as JSON
        request: Optional Flask request object for IP/user_agent extraction
        
    Note:
        This function adds the activity to the session but does NOT commit.
        The caller should commit after their own operations to ensure
        the activity is persisted with the rest of the transaction.
    """
    try:
        ip_address = None
        user_agent = None
        
        if request:
            ip_address = request.remote_addr
            user_agent = request.headers.get('User-Agent')
        
        meta_data = None
        if metadata:
            if isinstance(metadata, dict):
                meta_data = json.dumps(metadata)
            else:
                meta_data = str(metadata)
        
        activity = UserActivity(
            user_id=user_id,
            activity_type=activity_type,
            target_type=target_type,
            target_id=target_id,
            session_id=session_id,
            meta_data=meta_data,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        db.session.add(activity)
        
    except Exception as e:
        logger.error(f"Activity logging failed: {e}")
        pass


def get_user_activity_summary(user_id):
    """
    Get activity summary for a user.
    
    Queries across orders, activity logs, and reviews to return:
    - total_delivered_orders: Number of delivered orders
    - total_amount_spent: Sum of all order totals
    - favourite_category: Category with most ordered items
    - favourite_item: Most ordered menu item
    - total_reviews: Number of reviews submitted
    - member_since: Account creation date
    - last_active: Most recent activity timestamp
    
    Args:
        user_id: User ID
        
    Returns:
        Dictionary with summary statistics
    """
    from app.models import User
    
    user = User.query.get(user_id)
    if not user:
        return None
    
    # Total delivered orders
    delivered_orders = Order.query.filter_by(
        user_id=user_id, 
        status='delivered'
    ).all()
    total_delivered_orders = len(delivered_orders)
    
    # Total amount spent
    total_amount_spent = sum(order.total_amount for order in delivered_orders)
    
    # Favourite category (by most ordered items)
    favourite_category = None
    category_counts = {}
    
    for order in delivered_orders:
        for item in order.order_items:
            menu_item = MenuItem.query.get(item.menu_item_id)
            if menu_item and menu_item.category:
                cat_name = menu_item.category.name
                category_counts[cat_name] = category_counts.get(cat_name, 0) + item.quantity
    
    if category_counts:
        favourite_category = max(category_counts, key=category_counts.get)
    
    # Favourite item (by order count)
    favourite_item = None
    item_counts = {}
    
    for order in delivered_orders:
        for item in order.order_items:
            item_counts[item.menu_item_id] = item_counts.get(item.menu_item_id, 0) + item.quantity
    
    if item_counts:
        top_item_id = max(item_counts, key=item_counts.get)
        top_item = MenuItem.query.get(top_item_id)
        if top_item:
            favourite_item = {
                'id': top_item.id,
                'name': top_item.name,
                'order_count': item_counts[top_item_id]
            }
    
    # Total reviews
    total_reviews = Review.query.filter_by(user_id=user_id).count()
    
    # Member since
    member_since = user.created_at.isoformat() if user.created_at else None
    
    # Last active (most recent activity or order)
    last_activity = UserActivity.query.filter_by(user_id=user_id).order_by(
        desc(UserActivity.created_at)
    ).first()
    
    last_active = None
    if last_activity:
        last_active = last_activity.created_at.isoformat()
    elif delivered_orders:
        latest_order = max(delivered_orders, key=lambda o: o.ordered_at)
        last_active = latest_order.ordered_at.isoformat() if latest_order.ordered_at else None
    
    return {
        'total_delivered_orders': total_delivered_orders,
        'total_amount_spent': round(total_amount_spent, 2),
        'favourite_category': favourite_category,
        'favourite_item': favourite_item,
        'total_reviews': total_reviews,
        'member_since': member_since,
        'last_active': last_active
    }


def calculate_profile_completion(user):
    """
    Calculate weighted profile completion percentage.
    
    Weighting scheme (higher weight = more important for recommendations):
    - Dietary preferences: 25% (highest - directly filters recommendations)
    - Default address + city: 20% (high - affects delivery)
    - First name: 10%
    - Phone: 10%
    - Has placed first order: 15% (important signal)
    - Avatar: 5%
    - Bio: 5%
    - Last name: 5%
    - Email: 5% (always present from registration)
    
    Args:
        user: User object
        
    Returns:
        Dictionary with:
        - percentage: Integer rounded to nearest whole number
        - completed_fields: List of completed field names
        - missing_fields: List of objects with field, label, explanation
    """
    weights = {
        'dietary_preferences': 25,
        'default_address': 10,
        'city': 10,
        'first_name': 10,
        'phone': 10,
        'has_placed_order': 15,
        'avatar': 5,
        'bio': 5,
        'last_name': 5,
    }
    
    missing_fields = []
    completed_weight = 0
    
    # Check dietary preferences (highest weight)
    if user.preferences:
        prefs = user.preferences
        has_dietary = any([
            prefs.vegetarian,
            prefs.vegan, 
            prefs.halal,
            prefs.gluten_free
        ])
        if has_dietary:
            completed_weight += weights['dietary_preferences']
        else:
            missing_fields.append({
                'field': 'dietary_preferences',
                'label': 'Dietary Preferences',
                'explanation': 'Set your dietary preferences to get personalized recommendations that match your needs'
            })
    else:
        missing_fields.append({
            'field': 'dietary_preferences',
            'label': 'Dietary Preferences', 
            'explanation': 'Set your dietary preferences to get personalized recommendations that match your needs'
        })
    
    # Default address
    if user.default_address:
        completed_weight += weights['default_address']
    else:
        missing_fields.append({
            'field': 'default_address',
            'label': 'Delivery Address',
            'explanation': 'Add your delivery address to see menu items available in your area'
        })
    
    # City
    if user.city:
        completed_weight += weights['city']
    else:
        missing_fields.append({
            'field': 'city',
            'label': 'City',
            'explanation': 'Add your city to get location-based recommendations and accurate delivery estimates'
        })
    
    # First name
    if user.first_name:
        completed_weight += weights['first_name']
    else:
        missing_fields.append({
            'field': 'first_name',
            'label': 'First Name',
            'explanation': 'Add your first name for personalized experience'
        })
    
    # Phone
    if user.phone:
        completed_weight += weights['phone']
    else:
        missing_fields.append({
            'field': 'phone',
            'label': 'Phone Number',
            'explanation': 'Add your phone for delivery updates and order notifications'
        })
    
    # Has placed order (check if user has any orders)
    has_orders = Order.query.filter_by(user_id=user.id).count() > 0
    if has_orders:
        completed_weight += weights['has_placed_order']
    else:
        missing_fields.append({
            'field': 'has_placed_order',
            'label': 'First Order',
            'explanation': 'Place your first order to help us understand your preferences'
        })
    
    # Avatar
    if user.avatar_url:
        completed_weight += weights['avatar']
    else:
        missing_fields.append({
            'field': 'avatar',
            'label': 'Profile Picture',
            'explanation': 'Add a profile picture for a personalized experience'
        })
    
    # Bio
    if user.bio:
        completed_weight += weights['bio']
    else:
        missing_fields.append({
            'field': 'bio',
            'label': 'Bio',
            'explanation': 'Add a short bio to help us recommend food that matches your taste'
        })
    
    # Last name
    if user.last_name:
        completed_weight += weights['last_name']
    else:
        missing_fields.append({
            'field': 'last_name',
            'label': 'Last Name',
            'explanation': 'Add your last name for order receipts'
        })
    
    # Email is always present (registration requirement)
    completed_weight += weights['email']
    
    percentage = round(completed_weight)
    
    completed_fields = [k for k in weights if k not in [m['field'] for m in missing_fields]]
    
    return {
        'percentage': percentage,
        'completed_fields': completed_fields,
        'missing_fields': missing_fields
    }
