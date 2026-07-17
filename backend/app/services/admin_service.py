"""
Admin Service

Comprehensive admin dashboard analytics and user management.
"""

import os
import json
from datetime import datetime, timedelta
from sqlalchemy import func, desc
from app.extensions import db
from app.models import (
    User, UserPreference, MenuItem, Category, Order, OrderItem, 
    Review, Recommendation, UserActivity, AdminLog
)


def get_dashboard_statistics():
    """
    Comprehensive dashboard statistics for admin overview.
    
    Returns dict with:
    - overview: total users, new users today/week, total orders, orders today, 
      revenue today/week/month, orders by status, menu items count, average rating
    - revenue_chart: 30 days of daily revenue and order count
    - orders_by_status: count per status
    - top_items: top 10 items by orders
    - category_breakdown: orders and revenue by category
    - recent_orders: last 10 orders
    - model_status: ML model info
    """
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=7)
    month_start = today_start - timedelta(days=30)
    
    # ===== OVERVIEW =====
    
    # Total registered users
    total_users = User.query.count()
    
    # New users today
    new_users_today = User.query.filter(
        User.created_at >= today_start
    ).count()
    
    # New users this week
    new_users_week = User.query.filter(
        User.created_at >= week_start
    ).count()
    
    # Total orders ever
    total_orders = Order.query.count()
    
    # Orders placed today
    orders_today = Order.query.filter(
        Order.ordered_at >= today_start
    ).count()
    
    # Revenue today (delivered orders only)
    revenue_today = db.session.query(func.sum(Order.total_amount)).filter(
        Order.status == 'delivered',
        Order.ordered_at >= today_start
    ).scalar() or 0
    
    # Revenue this week
    revenue_week = db.session.query(func.sum(Order.total_amount)).filter(
        Order.status == 'delivered',
        Order.ordered_at >= week_start
    ).scalar() or 0
    
    # Revenue this month
    revenue_month = db.session.query(func.sum(Order.total_amount)).filter(
        Order.status == 'delivered',
        Order.ordered_at >= month_start
    ).scalar() or 0
    
    # Orders by status
    status_counts = {}
    for status in ['pending', 'confirmed', 'preparing', 'out_for_delivery', 'delivered', 'cancelled']:
        count = Order.query.filter_by(status=status).count()
        status_counts[status] = count
    
    # Available menu items
    menu_items_count = MenuItem.query.filter_by(is_available=True).count()
    
    # Overall average rating (approved reviews only)
    avg_rating = db.session.query(func.avg(Review.rating)).filter(
        Review.is_approved == True,
        Review.is_flagged == False
    ).scalar()
    overall_rating = round(float(avg_rating), 2) if avg_rating else None
    
    overview = {
        'total_users': total_users,
        'new_users_today': new_users_today,
        'new_users_week': new_users_week,
        'total_orders': total_orders,
        'orders_today': orders_today,
        'revenue_today': round(float(revenue_today), 2),
        'revenue_week': round(float(revenue_week), 2),
        'revenue_month': round(float(revenue_month), 2),
        'orders_by_status': status_counts,
        'menu_items_count': menu_items_count,
        'average_rating': overall_rating
    }
    
    # ===== REVENUE CHART (30 days) =====
    
    revenue_chart = []
    for i in range(30):
        day_date = today_start - timedelta(days=29-i)
        day_end = day_date + timedelta(days=1)
        
        day_revenue = db.session.query(func.sum(Order.total_amount)).filter(
            Order.status == 'delivered',
            Order.ordered_at >= day_date,
            Order.ordered_at < day_end
        ).scalar() or 0
        
        day_orders = Order.query.filter(
            Order.ordered_at >= day_date,
            Order.ordered_at < day_end
        ).count()
        
        revenue_chart.append({
            'date': day_date.strftime('%Y-%m-%d'),
            'revenue': round(float(day_revenue), 2),
            'order_count': day_orders
        })
    
    # ===== ORDERS BY STATUS (for chart) =====
    
    orders_by_status = []
    for status in ['pending', 'confirmed', 'preparing', 'out_for_delivery', 'delivered', 'cancelled']:
        count = Order.query.filter_by(status=status).count()
        orders_by_status.append({
            'status': status,
            'count': count
        })
    
    # ===== TOP ITEMS =====
    
    top_items = db.session.query(
        MenuItem.id,
        MenuItem.name,
        MenuItem.price,
        MenuItem.avg_rating,
        func.sum(OrderItem.quantity).label('total_orders'),
        func.sum(OrderItem.subtotal).label('total_revenue')
    ).join(OrderItem).join(Order).filter(
        Order.status == 'delivered'
    ).group_by(MenuItem.id).order_by(
        func.sum(OrderItem.quantity).desc()
    ).limit(10).all()
    
    top_items_list = []
    for item in top_items:
        top_items_list.append({
            'id': item.id,
            'name': item.name,
            'price': item.price,
            'avg_rating': item.avg_rating,
            'total_orders': item.total_orders or 0,
            'total_revenue': round(float(item.total_revenue or 0), 2)
        })
    
    # ===== CATEGORY BREAKDOWN =====
    
    categories = Category.query.filter_by(is_active=True).all()
    category_breakdown = []
    
    for cat in categories:
        # Get items in this category
        item_ids = db.session.query(MenuItem.id).filter_by(category_id=cat.id).all()
        item_ids = [i[0] for i in item_ids]
        
        if not item_ids:
            continue
        
        # Get orders for items in this category
        orders = db.session.query(
            func.count(OrderItem.id).label('order_count'),
            func.sum(OrderItem.subtotal).label('revenue')
        ).join(
            Order, OrderItem.order_id == Order.id
        ).filter(
            OrderItem.menu_item_id.in_(item_ids),
            Order.status == 'delivered'
        ).first()
        
        category_breakdown.append({
            'category': cat.name,
            'order_count': orders.order_count or 0,
            'revenue': round(float(orders.revenue or 0), 2)
        })
    
    # ===== RECENT ORDERS =====
    
    recent_orders = Order.query.order_by(
        Order.ordered_at.desc()
    ).limit(10).all()
    
    recent_orders_list = []
    for order in recent_orders:
        user = User.query.get(order.user_id)
        recent_orders_list.append({
            'id': order.id,
            'order_id': order.order_id,
            'user_email': user.email if user else 'Unknown',
            'status': order.status,
            'total': order.total_amount,
            'ordered_at': order.ordered_at.isoformat() if order.ordered_at else None
        })
    
    # ===== MODEL STATUS =====
    
    model_status = {'exists': False}
    try:
        model_dir = os.path.join(os.path.dirname(__file__), '..', 'ml', 'models')
        latest_path = os.path.join(model_dir, 'latest.json')
        if os.path.exists(latest_path):
            with open(latest_path, 'r') as f:
                model_status = json.load(f)
            model_status['exists'] = True
    except Exception:
        pass
    
    # Activity count as proxy for data readiness
    activity_count = UserActivity.query.count()
    model_status['activity_count'] = activity_count
    
    return {
        'overview': overview,
        'revenue_chart': revenue_chart,
        'orders_by_status': orders_by_status,
        'top_items': top_items_list,
        'category_breakdown': category_breakdown,
        'recent_orders': recent_orders_list,
        'model_status': model_status
    }


def get_users_list(page=1, per_page=50, search=None, role=None, is_active=None):
    """
    Get paginated list of users with filtering.
    
    Args:
        page: Page number
        per_page: Items per page
        search: Search string (matches email and username)
        role: Filter by role ('customer', 'admin')
        is_active: Filter by active status
        
    Returns:
        Paginated query result
    """
    query = User.query
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            db.or_(
                User.email.ilike(search_term),
                User.username.ilike(search_term)
            )
        )
    
    if role:
        query = query.filter_by(role=role)
    
    if is_active is not None:
        query = query.filter_by(is_active=is_active)
    
    query = query.order_by(User.created_at.desc())
    
    return query.paginate(page=page, per_page=per_page, error_out=False)


def get_user_with_stats(user_id):
    """
    Get full user profile with stats for admin inspection.
    
    Args:
        user_id: User ID
        
    Returns:
        dict: User data with order count, total spent, review count, last orders
    """
    user = User.query.get(user_id)
    if not user:
        return None
    
    # Order count and total spent
    orders = Order.query.filter_by(user_id=user_id, status='delivered').all()
    order_count = len(orders)
    total_spent = sum(o.total_amount for o in orders)
    
    # Review count
    review_count = Review.query.filter_by(user_id=user_id).count()
    
    # Last 10 orders
    last_orders = Order.query.filter_by(
        user_id=user_id
    ).order_by(Order.ordered_at.desc()).limit(10).all()
    
    orders_list = []
    for order in last_orders:
        orders_list.append({
            'id': order.id,
            'order_id': order.order_id,
            'status': order.status,
            'total': order.total_amount,
            'ordered_at': order.ordered_at.isoformat() if order.ordered_at else None
        })
    
    # Activity summary
    activity_count = UserActivity.query.filter_by(user_id=user_id).count()
    last_activity = UserActivity.query.filter_by(
        user_id=user_id
    ).order_by(UserActivity.created_at.desc()).first()
    
    return {
        'user': user.to_dict(),
        'preferences': user.preferences.to_dict() if user.preferences else None,
        'stats': {
            'order_count': order_count,
            'total_spent': round(total_spent, 2),
            'review_count': review_count,
            'activity_count': activity_count,
            'last_activity': last_activity.created_at.isoformat() if last_activity else None
        },
        'recent_orders': orders_list
    }


def toggle_user_active(user_id):
    """
    Toggle user's is_active flag.
    
    Args:
        user_id: User ID
        
    Returns:
        Updated user dict
        
    Raises:
        ValueError: If user not found
    """
    user = User.query.get(user_id)
    if not user:
        raise ValueError("User not found")
    
    user.is_active = not user.is_active
    db.session.commit()
    
    # Log action
    admin_log = AdminLog(
        admin_id=None,  # Will be set from JWT in route
        action='user_toggle_active',
        target_type='user',
        target_id=user_id,
        details=f"Set is_active to {user.is_active}"
    )
    try:
        db.session.add(admin_log)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Failed to create admin log: {e}")
    
    return user.to_dict()


def get_menu_analytics():
    """
    Get per-item analytics for menu management.
    
    Returns list sorted by total orders descending with:
    - total_orders, revenue, avg_rating, review_count
    - recommendation shown count, clicked count, CTR
    """
    items = MenuItem.query.filter_by(is_available=True).all()
    
    analytics = []
    
    for item in items:
        # Get order stats
        order_stats = db.session.query(
            func.sum(OrderItem.quantity).label('total_orders'),
            func.sum(OrderItem.subtotal).label('revenue')
        ).join(Order).filter(
            OrderItem.menu_item_id == item.id,
            Order.status == 'delivered'
        ).first()
        
        # Get review stats
        review_count = Review.query.filter_by(
            menu_item_id=item.id,
            is_approved=True,
            is_flagged=False
        ).count()
        
        # Get recommendation stats
        rec_shown = Recommendation.query.filter_by(menu_item_id=item.id).count()
        rec_clicked = Recommendation.query.filter_by(
            menu_item_id=item.id,
            was_clicked=True
        ).count()
        
        ctr = (rec_clicked / rec_shown * 100) if rec_shown > 0 else 0
        
        analytics.append({
            'id': item.id,
            'name': item.name,
            'category': item.category.name if item.category else None,
            'price': item.price,
            'is_available': item.is_available,
            'total_orders': order_stats.total_orders or 0,
            'revenue': round(float(order_stats.revenue or 0), 2),
            'avg_rating': item.avg_rating,
            'review_count': review_count,
            'rec_shown': rec_shown,
            'rec_clicked': rec_clicked,
            'ctr': round(ctr, 2)
        })
    
    # Sort by total orders descending
    analytics.sort(key=lambda x: x['total_orders'], reverse=True)
    
    return analytics


def get_recommendation_analytics():
    """
    Get aggregate recommendation performance metrics.
    
    Returns: total shown, clicked, ordered, CTR, conversion rate, model version
    """
    # Total recommendations shown
    total_shown = Recommendation.query.count()
    
    # Total clicked
    total_clicked = Recommendation.query.filter_by(was_clicked=True).count()
    
    # Total resulting in orders
    total_ordered = Recommendation.query.filter_by(was_ordered=True).count()
    
    # CTR
    ctr = (total_clicked / total_shown * 100) if total_shown > 0 else 0
    
    # Conversion rate (clicked → ordered)
    conversion = (total_ordered / total_clicked * 100) if total_clicked > 0 else 0
    
    # Model version
    model_version = None
    try:
        model_dir = os.path.join(os.path.dirname(__file__), '..', 'ml', 'models')
        latest_path = os.path.join(model_dir, 'latest.json')
        if os.path.exists(latest_path):
            with open(latest_path, 'r') as f:
                model_data = json.load(f)
                model_version = model_data.get('model_version')
    except Exception:
        pass
    
    return {
        'total_shown': total_shown,
        'total_clicked': total_clicked,
        'total_ordered': total_ordered,
        'click_through_rate': round(ctr, 2),
        'conversion_rate': round(conversion, 2),
        'model_version': model_version
    }


def get_admin_logs(page=1, per_page=50, admin_id=None, action=None):
    """
    Get paginated admin logs.
    
    Args:
        page: Page number
        per_page: Items per page
        admin_id: Filter by admin user
        action: Filter by action type
        
    Returns:
        Paginated query result
    """
    query = AdminLog.query
    
    if admin_id:
        query = query.filter_by(admin_user_id=admin_id)
    
    if action:
        query = query.filter_by(action=action)
    
    query = query.order_by(AdminLog.created_at.desc())
    
    return query.paginate(page=page, per_page=per_page, error_out=False)


def get_activity_feed(limit=100):
    """
    Get recent activity across all users for monitoring.
    
    Args:
        limit: Max rows to return
        
    Returns:
        List of recent UserActivity rows
    """
    activities = UserActivity.query.order_by(
        UserActivity.created_at.desc()
    ).limit(limit).all()
    
    result = []
    for activity in activities:
        user = User.query.get(activity.user_id)
        result.append({
            'id': activity.id,
            'user_email': user.email if user else 'Unknown',
            'activity_type': activity.activity_type,
            'target_type': activity.target_type,
            'target_id': activity.target_id,
            'created_at': activity.created_at.isoformat() if activity.created_at else None
        })
    
    return result
