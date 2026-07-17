from sqlalchemy import func
from app.extensions import db
from app.models import MenuItem, Review, Order, OrderItem, UserActivity


class ReviewServiceError(Exception):
    """Custom exception for review service errors"""
    def __init__(self, message, status_code=400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def can_user_review_menu_item(user_id, menu_item_id):
    """
    Check if a user can review a specific menu item.
    
    Business rules:
    1. User must have an order in delivered status containing this item
    2. User must not have already reviewed this item
    
    Args:
        user_id: User ID
        menu_item_id: Menu item ID
        
    Returns:
        Dictionary with can_review (bool) and reason (string)
    """
    # Check if user already reviewed this item
    existing_review = Review.query.filter_by(
        user_id=user_id,
        menu_item_id=menu_item_id
    ).first()
    
    if existing_review:
        return {
            'can_review': False,
            'reason': 'You have already reviewed this item'
        }
    
    # Check if user has a delivered order with this item
    delivered_order_item = db.session.query(OrderItem).join(Order).filter(
        Order.user_id == user_id,
        OrderItem.menu_item_id == menu_item_id,
        Order.status == 'delivered'
    ).first()
    
    if not delivered_order_item:
        return {
            'can_review': False,
            'reason': 'You can only review items from delivered orders'
        }
    
    return {
        'can_review': True,
        'reason': 'You can review this item'
    }


def create_review(user_id, menu_item_id, rating, title=None, comment=None):
    """
    Create a new review with eligibility enforcement.
    
    Business rules enforced:
    1. User must have a delivered order containing this menu item
    2. User cannot review the same item twice (unique constraint)
    
    After saving, recalculates MenuItem's avg_rating.
    
    Args:
        user_id: User ID
        menu_item_id: Menu item ID
        rating: Rating (1-5)
        title: Optional title
        comment: Optional comment
        
    Returns:
        Created Review object
        
    Raises:
        ReviewServiceError: If eligibility rules fail
    """
    # Check eligibility
    eligibility = can_user_review_menu_item(user_id, menu_item_id)
    if not eligibility['can_review']:
        raise ReviewServiceError(eligibility['reason'], 400)
    
    # Get the delivered order that contains this item (for linking)
    order_item = db.session.query(OrderItem).join(Order).filter(
        Order.user_id == user_id,
        OrderItem.menu_item_id == menu_item_id,
        Order.status == 'delivered'
    ).first()
    
    review = Review(
        user_id=user_id,
        menu_item_id=menu_item_id,
        order_id=order_item.order_id if order_item else None,
        rating=rating,
        title=title,
        comment=comment,
        is_approved=True,  # Auto-approve for now
        is_flagged=False
    )
    
    db.session.add(review)
    db.session.commit()
    
    # Recalculate avg_rating for the menu item
    recalculate_menu_item_rating(menu_item_id)
    
    # Log activity
    activity = UserActivity(
        user_id=user_id,
        activity_type='review_submitted',
        target_type='menu_item',
        target_id=menu_item_id,
        meta_data=f'{{"rating": {rating}, "review_id": {review.id}}}'
    )
    db.session.add(activity)
    db.session.commit()
    
    return review


def get_reviews_for_menu_item(menu_item_id, page=1, per_page=10):
    """
    Get paginated approved reviews for a menu item.
    
    Args:
        menu_item_id: Menu item ID
        page: Page number
        per_page: Items per page
        
    Returns:
        Paginated query result
    """
    query = Review.query.filter_by(
        menu_item_id=menu_item_id,
        is_approved=True
    ).order_by(Review.created_at.desc())
    
    return query.paginate(page=page, per_page=per_page, error_out=False)


def get_user_reviews(user_id, page=1, per_page=20):
    """
    Get all reviews submitted by a user.
    
    Args:
        user_id: User ID
        page: Page number
        per_page: Items per page
        
    Returns:
        Paginated query result
    """
    query = Review.query.filter_by(user_id=user_id).order_by(Review.created_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def recalculate_menu_item_rating(menu_item_id):
    """
    Recalculate avg_rating for a menu item.
    
    Runs an aggregate query across all approved (and not flagged) reviews.
    
    Args:
        menu_item_id: Menu item ID
    """
    result = db.session.query(func.avg(Review.rating)).filter(
        Review.menu_item_id == menu_item_id,
        Review.is_approved == True,
        Review.is_flagged == False
    ).scalar()
    
    menu_item = MenuItem.query.get(menu_item_id)
    if menu_item:
        menu_item.avg_rating = float(result) if result else None
        db.session.commit()


def get_admin_reviews(filters=None, page=1, per_page=50):
    """
    Get paginated reviews for admin view.
    
    Args:
        filters: Dictionary with:
            - is_flagged: Filter by flagged status
            - is_approved: Filter by approval status
        page: Page number
        per_page: Items per page
        
    Returns:
        Paginated query result
    """
    if filters is None:
        filters = {}
    
    query = Review.query
    
    if filters.get('is_flagged') is not None:
        query = query.filter_by(is_flagged=filters['is_flagged'])
    
    if filters.get('is_approved') is not None:
        query = query.filter_by(is_approved=filters['is_approved'])
    
    query = query.order_by(Review.created_at.desc())
    
    return query.paginate(page=page, per_page=per_page, error_out=False)


def approve_review(review_id):
    """
    Approve a review (admin action).
    
    Sets is_approved=True, is_flagged=False, then recalculates avg_rating.
    
    Args:
        review_id: Review ID
        
    Returns:
        Updated Review object
        
    Raises:
        ReviewServiceError: If review not found
    """
    review = Review.query.get(review_id)
    
    if not review:
        raise ReviewServiceError("Review not found", 404)
    
    review.is_approved = True
    review.is_flagged = False
    db.session.commit()
    
    # Recalculate rating
    recalculate_menu_item_rating(review.menu_item_id)
    
    return review


def flag_review(review_id):
    """
    Flag a review (admin action).
    
    Sets is_flagged=True, is_approved=False, then recalculates avg_rating.
    
    Args:
        review_id: Review ID
        
    Returns:
        Updated Review object
        
    Raises:
        ReviewServiceError: If review not found
    """
    review = Review.query.get(review_id)
    
    if not review:
        raise ReviewServiceError("Review not found", 404)
    
    review.is_flagged = True
    review.is_approved = False
    db.session.commit()
    
    # Recalculate rating
    recalculate_menu_item_rating(review.menu_item_id)
    
    return review


def get_admin_review_summary():
    """
    Get aggregate statistics for admin dashboard.
    
    Returns:
        Dictionary with:
            - total_reviews: Total number of approved reviews
            - average_rating: Overall average rating across all items
            - flagged_count: Number of flagged reviews
            - top_five: Top 5 items by avg_rating
            - bottom_five: Bottom 5 items by avg_rating
    """
    # Total approved reviews
    total_reviews = Review.query.filter_by(is_approved=True, is_flagged=False).count()
    
    # Overall average rating
    avg_result = db.session.query(func.avg(Review.rating)).filter(
        Review.is_approved == True,
        Review.is_flagged == False
    ).scalar()
    average_rating = float(avg_result) if avg_result else None
    
    # Flagged count
    flagged_count = Review.query.filter_by(is_flagged=True).count()
    
    # Top 5 items by rating
    top_items = MenuItem.query.filter(
        MenuItem.avg_rating.isnot(None)
    ).order_by(MenuItem.avg_rating.desc()).limit(5).all()
    top_five = [
        {
            'id': item.id,
            'name': item.name,
            'avg_rating': item.avg_rating,
            'total_orders': item.total_orders
        }
        for item in top_items
    ]
    
    # Bottom 5 items by rating
    bottom_items = MenuItem.query.filter(
        MenuItem.avg_rating.isnot(None)
    ).order_by(MenuItem.avg_rating.asc()).limit(5).all()
    bottom_five = [
        {
            'id': item.id,
            'name': item.name,
            'avg_rating': item.avg_rating,
            'total_orders': item.total_orders
        }
        for item in bottom_items
    ]
    
    return {
        'total_reviews': total_reviews,
        'average_rating': average_rating,
        'flagged_count': flagged_count,
        'top_five': top_five,
        'bottom_five': bottom_five
    }
