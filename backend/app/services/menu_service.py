from app.extensions import db
from app.models import Category, MenuItem, UserActivity
from app.utils import slugify
from flask import request


class MenuServiceError(Exception):
    """Custom exception for menu service errors"""
    def __init__(self, message, status_code=400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def get_categories(include_inactive=False):
    """
    Get categories ordered by display_order.
    
    Args:
        include_inactive: If True, include inactive categories (for admin use)
        
    Returns:
        List of Category objects
    """
    query = Category.query
    if not include_inactive:
        query = query.filter_by(is_active=True)
    return query.order_by(Category.display_order).all()


def get_items(filters=None, page=1, per_page=20):
    """
    Get items with flexible filtering and pagination.
    
    Args:
        filters: Dictionary containing:
            - category_slug: Filter by category slug
            - vegetarian, vegan, halal, gluten_free: Dietary filters
            - price_min, price_max: Price range
            - spice_level: Exact spice level
            - search: Search string (matches name or description)
            - is_available: Filter by availability
            - sort: Sort option (price_asc, price_desc, rating, popular, newest)
        page: Page number
        per_page: Items per page
        
    Returns:
        Paginated query result
    """
    if filters is None:
        filters = {}
    
    query = MenuItem.query
    
    # Category filter
    if filters.get('category_slug'):
        category = Category.query.filter_by(slug=filters['category_slug']).first()
        if category:
            query = query.filter_by(category_id=category.id)
    
    # Dietary filters
    if filters.get('vegetarian'):
        query = query.filter_by(vegetarian=True)
    if filters.get('vegan'):
        query = query.filter_by(vegan=True)
    if filters.get('halal'):
        query = query.filter_by(halal=True)
    if filters.get('gluten_free'):
        query = query.filter_by(gluten_free=True)
    
    # Price range
    if filters.get('price_min'):
        query = query.filter(MenuItem.price >= filters['price_min'])
    if filters.get('price_max'):
        query = query.filter(MenuItem.price <= filters['price_max'])
    
    # Spice level
    if filters.get('spice_level'):
        query = query.filter_by(spice_level=filters['spice_level'])
    
    # Availability
    if filters.get('is_available') is not None:
        query = query.filter_by(is_available=filters['is_available'])
    else:
        # Default to available only for non-admin
        query = query.filter_by(is_available=True)
    
    # Search (case-insensitive on name and description)
    if filters.get('search'):
        search_term = f"%{filters['search']}%"
        query = query.filter(
            db.or_(
                MenuItem.name.ilike(search_term),
                MenuItem.description.ilike(search_term)
            )
        )
    
    # Sorting
    sort_option = filters.get('sort', 'popular')
    if sort_option == 'price_asc':
        query = query.order_by(MenuItem.price.asc())
    elif sort_option == 'price_desc':
        query = query.order_by(MenuItem.price.desc())
    elif sort_option == 'rating':
        query = query.order_by(MenuItem.avg_rating.desc())
    elif sort_option == 'newest':
        query = query.order_by(MenuItem.created_at.desc())
    else:  # popular (default)
        query = query.order_by(MenuItem.total_orders.desc())
    
    return query.paginate(page=page, per_page=per_page, error_out=False)


def get_item_by_id(item_id):
    """Get single item by ID"""
    item = MenuItem.query.get(item_id)
    if not item:
        raise MenuServiceError("Item not found", 404)
    return item


def get_item_by_slug(slug):
    """Get single item by slug"""
    item = MenuItem.query.filter_by(slug=slug).first()
    if not item:
        raise MenuServiceError("Item not found", 404)
    return item


def create_item(data):
    """
    Create a new menu item with auto-generated slug.
    
    Args:
        data: Dictionary with item fields
        
    Returns:
        Created MenuItem object
    """
    # Generate slug from name
    base_slug = slugify(data.get('name', ''))
    slug = slugify(data.get('name', ''), MenuItem, 'slug')
    
    # If slug is different (was made unique), use it
    if base_slug != slug:
        pass  # slugify already handled uniqueness
    
    item = MenuItem(
        name=data.get('name'),
        slug=slug,
        description=data.get('description'),
        price=data.get('price'),
        image_url=data.get('image_url'),
        category_id=data.get('category_id'),
        vegetarian=data.get('vegetarian', False),
        vegan=data.get('vegan', False),
        halal=data.get('halal', False),
        gluten_free=data.get('gluten_free', False),
        allergens=data.get('allergens'),
        cuisine_tag=data.get('cuisine_tag'),
        spice_level=data.get('spice_level', 1),
        calories=data.get('calories'),
        protein=data.get('protein'),
        carbohydrates=data.get('carbohydrates'),
        fat=data.get('fat'),
        is_available=data.get('is_available', True)
    )
    
    db.session.add(item)
    db.session.commit()
    
    return item


def update_item(item, data):
    """
    Partial update for a menu item.
    
    Args:
        item: MenuItem object to update
        data: Dictionary of fields to update
        
    Returns:
        Updated MenuItem object
    """
    import traceback
    try:
        # If name changes, regenerate slug
        if 'name' in data and data['name'] != item.name:
            item.name = data['name']
            item.slug = slugify(data['name'], MenuItem, 'slug')
        
        # Update other fields if present
        updatable_fields = [
            'description', 'price', 'image_url', 'category_id',
            'vegetarian', 'vegan', 'halal', 'gluten_free', 'allergens',
            'cuisine_tag', 'spice_level', 'calories', 'protein', 
            'carbohydrates', 'fat', 'is_available'
        ]
        
        for field in updatable_fields:
            if field in data and data[field] is not None:
                setattr(item, field, data[field])
        
        db.session.commit()
        return item
    except Exception as e:
        db.session.rollback()
        print(f"Error updating menu item: {e}")
        print(traceback.format_exc())
        raise


def deactivate_item(item):
    """
    Soft delete - set is_available to False.
    
    Args:
        item: MenuItem object
        
    Returns:
        Updated MenuItem object
    """
    item.is_available = False
    db.session.commit()
    return item


def search_items(query_str, limit=10):
    """
    Optimised search for autocomplete.
    
    Args:
        query_str: Search query
        limit: Maximum results
        
    Returns:
        List of MenuItem objects
    """
    if len(query_str) < 2:
        return []
    
    search_term = f"%{query_str}%"
    return MenuItem.query.filter(
        MenuItem.is_available == True,
        db.or_(
            MenuItem.name.ilike(search_term),
            MenuItem.description.ilike(search_term)
        )
    ).limit(limit).all()


def log_activity(user_id, activity_type, target_type=None, target_id=None, metadata=None):
    """
    Log user activity for recommendations.
    
    Args:
        user_id: User ID
        activity_type: Type of activity
        target_type: Optional target type (category, menu_item, etc.)
        target_id: Optional target ID
        metadata: Optional JSON metadata
    """
    import json
    
    activity = UserActivity(
        user_id=user_id,
        activity_type=activity_type,
        target_type=target_type,
        target_id=target_id,
        session_id=request.headers.get('X-Session-ID'),
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent'),
        meta_data=json.dumps(metadata) if metadata else None
    )
    db.session.add(activity)
    db.session.commit()


def create_category(data):
    """
    Create a new category.
    
    Args:
        data: Dictionary with category fields
        
    Returns:
        Created Category object
    """
    # Generate slug
    slug = slugify(data.get('name', ''), Category, 'slug')
    
    category = Category(
        name=data.get('name'),
        slug=slug,
        description=data.get('description'),
        image_url=data.get('image_url'),
        display_order=data.get('display_order', 0),
        is_active=data.get('is_active', True)
    )
    
    db.session.add(category)
    db.session.commit()
    
    return category


def update_category(category, data):
    """
    Update a category.
    
    Args:
        category: Category object
        data: Dictionary of fields to update
        
    Returns:
        Updated Category object
    """
    if 'name' in data and data['name'] != category.name:
        category.name = data['name']
        category.slug = slugify(data['name'], Category, 'slug')
    
    updatable_fields = ['description', 'image_url', 'display_order', 'is_active']
    for field in updatable_fields:
        if field in data:
            setattr(category, field, data[field])
    
    db.session.commit()
    return category