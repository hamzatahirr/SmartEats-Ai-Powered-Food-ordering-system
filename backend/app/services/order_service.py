import uuid
import secrets
import string
from datetime import datetime, timedelta
from sqlalchemy.orm import joinedload
from app.extensions import db
from app.models import MenuItem, Order, OrderItem, UserActivity, AdminLog


class OrderServiceError(Exception):
    """Custom exception for order service errors"""
    def __init__(self, message, status_code=400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


PROMO_CODES = {
    'FIRST10': {'discount_rate': 0.10, 'description': '10% off your first order'},
    'SAVE20': {'discount_rate': 0.20, 'description': '20% off your order'},
    'HALFOFF': {'discount_rate': 0.50, 'description': '50% off - special offer!'},
    'WELCOME15': {'discount_rate': 0.15, 'description': '15% welcome discount'},
}

VALID_STATUS_TRANSITIONS = {
    'pending': ['confirmed', 'cancelled'],
    'confirmed': ['preparing', 'cancelled'],
    'preparing': ['out_for_delivery', 'cancelled'],
    'out_for_delivery': ['delivered'],
    'delivered': [],
    'cancelled': [],
}

DELIVERY_FEE = 49.0
TAX_RATE = 0.08


def generate_order_id():
    """Generate unique order ID like SMART-XXXXXX"""
    prefix = "SMART"
    chars = string.ascii_uppercase + string.digits
    random_part = ''.join(secrets.choice(chars) for _ in range(6))
    return f"{prefix}-{random_part}"


def validate_promo_code(code):
    """
    Validate promo code and return details.
    
    Args:
        code: Promo code string
        
    Returns:
        Dictionary with is_valid, discount_rate, message
    """
    if not code:
        return {'is_valid': False, 'discount_rate': 0, 'message': 'No promo code provided'}
    
    code_upper = code.upper().strip()
    
    if code_upper in PROMO_CODES:
        promo = PROMO_CODES[code_upper]
        return {
            'is_valid': True,
            'discount_rate': promo['discount_rate'],
            'message': promo['description']
        }
    
    return {'is_valid': False, 'discount_rate': 0, 'message': 'Invalid promo code'}


def calculate_order_pricing(items_subtotal, promo_code=None):
    """
    Calculate pricing breakdown for an order.
    
    Args:
        items_subtotal: Sum of all item subtotals
        promo_code: Optional promo code string
        
    Returns:
        Dictionary with subtotal, discount, delivery_fee, tax, total
    """
    discount_amount = 0.0
    
    if promo_code:
        promo = validate_promo_code(promo_code)
        if promo['is_valid']:
            discount_amount = items_subtotal * promo['discount_rate']
    
    after_discount = items_subtotal - discount_amount
    delivery_fee = DELIVERY_FEE if after_discount > 0 else 0
    after_delivery = after_discount + delivery_fee
    tax = round(after_delivery * TAX_RATE, 2)
    total = round(after_delivery + tax, 2)
    
    return {
        'subtotal': items_subtotal,
        'discount_amount': discount_amount,
        'delivery_fee': delivery_fee,
        'tax': tax,
        'total': total
    }


def create_order(user_id, items, promo_code=None, delivery_address=None, delivery_city=None, delivery_notes=None, payment_method=None):
    """
    Create a new order with defensive validation.
    
    This is the most critical piece of business logic. It validates:
    - Every menu item exists and is available
    - Never trusts client prices - always reads from DB
    
    Args:
        user_id: ID of user placing order
        items: List of {menu_item_id, quantity, special_instructions}
        promo_code: Optional promo code
        delivery_address: Delivery address string
        delivery_city: Delivery city
        delivery_notes: Delivery notes
        payment_method: Payment method (CARD, COD, etc.)
        
    Returns:
        Created Order object
        
    Raises:
        OrderServiceError: If validation fails
    """
    if not items or len(items) == 0:
        raise OrderServiceError("No items in cart", 400)
    
    if len(items) > 50:
        raise OrderServiceError("Maximum 50 items per order", 400)
    
    menu_items_data = []
    items_subtotal = 0.0
    unavailable_items = []
    
    for item_data in items:
        menu_item_id = item_data.get('menu_item_id')
        quantity = item_data.get('quantity', 1)
        
        if not menu_item_id:
            raise OrderServiceError("Missing menu_item_id in cart item", 400)
        
        if not isinstance(quantity, int) or quantity < 1:
            raise OrderServiceError(f"Invalid quantity for item {menu_item_id}", 400)
        
        if quantity > 10:
            raise OrderServiceError(f"Maximum quantity per item is 10", 400)
        
        menu_item = MenuItem.query.get(menu_item_id)
        
        if not menu_item:
            raise OrderServiceError(f"Item with ID {menu_item_id} not found", 404)
        
        if not menu_item.is_available:
            unavailable_items.append(menu_item.name)
        
        item_subtotal = menu_item.price * quantity
        items_subtotal += item_subtotal
        
        menu_items_data.append({
            'menu_item': menu_item,
            'quantity': quantity,
            'unit_price': menu_item.price,
            'item_subtotal': item_subtotal,
            'special_instructions': item_data.get('special_instructions')
        })
    
    if unavailable_items:
        raise OrderServiceError(
            f"The following items are currently unavailable: {', '.join(unavailable_items)}. Please remove them from your cart.",
            400
        )
    
    pricing = calculate_order_pricing(items_subtotal, promo_code)
    
    order = Order(
        user_id=user_id,
        order_id=generate_order_id(),
        status='pending',
        subtotal=pricing['subtotal'],
        delivery_fee=pricing['delivery_fee'],
        tax=pricing['tax'],
        total_amount=pricing['total'],
        promo_code=promo_code.upper() if promo_code else None,
        discount_amount=pricing['discount_amount'],
        delivery_address=delivery_address,
        delivery_city=delivery_city,
        delivery_notes=delivery_notes,
        payment_method=payment_method,
        payment_status='unpaid'
    )
    
    db.session.add(order)
    db.session.flush()
    
    for item_data in menu_items_data:
        menu_item = item_data['menu_item']
        
        order_item = OrderItem(
            order_id=order.id,
            menu_item_id=menu_item.id,
            item_name=menu_item.name,
            item_image_url=menu_item.image_url,
            unit_price=item_data['unit_price'],
            quantity=item_data['quantity'],
            subtotal=item_data['item_subtotal'],
            special_instructions=item_data['special_instructions']
        )
        db.session.add(order_item)
        
        menu_item.total_orders = (menu_item.total_orders or 0) + item_data['quantity']
        
        activity = UserActivity(
            user_id=user_id,
            activity_type='order_placed',
            target_type='menu_item',
            target_id=menu_item.id,
            meta_data=f'{{"order_id": "{order.order_id}", "quantity": {item_data["quantity"]}}}'
        )
        db.session.add(activity)
    
    db.session.commit()
    
    return order


def get_user_orders(user_id, status=None, page=1, per_page=20):
    """
    Get paginated order history for a user.
    
    Args:
        user_id: User ID
        status: Optional status filter
        page: Page number
        per_page: Items per page
        
    Returns:
        Paginated query result
    """
    query = Order.query.filter_by(user_id=user_id).options(
        joinedload(Order.order_items)
    )
    
    if status:
        query = query.filter_by(status=status)
    
    query = query.order_by(Order.ordered_at.desc())
    
    return query.paginate(page=page, per_page=per_page, error_out=False)


def get_order_by_id(order_id, user_id=None, is_admin=False):
    """
    Get single order by ID with ownership check.
    
    Args:
        order_id: Order ID
        user_id: User ID (if checking ownership)
        is_admin: If True, skip ownership check
        
    Returns:
        Order object
        
    Raises:
        OrderServiceError: If not found or unauthorized
    """
    order = Order.query.get(order_id)
    
    if not order:
        raise OrderServiceError("Order not found", 404)
    
    if not is_admin and order.user_id != user_id:
        raise OrderServiceError("Unauthorized", 403)
    
    return order


def update_order_status(order_id, new_status, admin_user_id=None):
    """
    Update order status with validation.
    
    Validates status transitions and sets timestamps.
    Logs all changes to AdminLog.
    
    Args:
        order_id: Order ID
        new_status: New status string
        admin_user_id: Admin user performing the change
        
    Returns:
        Updated Order object
        
    Raises:
        OrderServiceError: If invalid transition
    """
    order = Order.query.get(order_id)
    
    if not order:
        raise OrderServiceError("Order not found", 404)
    
    current_status = order.status
    
    if new_status not in VALID_STATUS_TRANSITIONS:
        raise OrderServiceError(f"Invalid status: {new_status}", 400)
    
    if new_status not in VALID_STATUS_TRANSITIONS.get(current_status, []):
        raise OrderServiceError(
            f"Invalid status transition from '{current_status}' to '{new_status}'. "
            f"Valid transitions: {VALID_STATUS_TRANSITIONS.get(current_status, [])}",
            400
        )
    
    old_status = order.status
    order.status = new_status
    
    if new_status == 'confirmed':
        order.confirmed_at = datetime.utcnow()
    
    if new_status == 'delivered':
        order.delivered_at = datetime.utcnow()
        order.payment_status = 'paid'
    
    if new_status == 'cancelled':
        pass
    
    db.session.commit()
    
    try:
        log_entry = AdminLog(
            admin_id=admin_user_id,
            action='order_status_change',
            target_type='order',
            target_id=order_id,
            details=f'Changed order status from {old_status} to {new_status}'
        )
        db.session.add(log_entry)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Failed to create admin log: {e}")
    
    return order


def cancel_order(order_id, user_id):
    """
    Cancel an order (customer action).
    
    Only allows cancellation when order is in pending or confirmed state.
    
    Args:
        order_id: Order ID
        user_id: User ID requesting cancellation
        
    Returns:
        Updated Order object
        
    Raises:
        OrderServiceError: If unauthorized or invalid state
    """
    order = Order.query.get(order_id)
    
    if not order:
        raise OrderServiceError("Order not found", 404)
    
    if order.user_id != user_id:
        raise OrderServiceError("Unauthorized", 403)
    
    if order.status not in ['pending', 'confirmed']:
        raise OrderServiceError(
            f"Cannot cancel order in '{order.status}' state. Orders can only be cancelled while pending or confirmed.",
            400
        )
    
    order.status = 'cancelled'
    db.session.commit()
    
    return order


def get_admin_orders(filters=None, page=1, per_page=50):
    """
    Get paginated orders for admin view.
    
    Args:
        filters: Dictionary with:
            - status: Filter by status
            - user_id: Filter by user
            - date_from: Start date
            - date_to: End date
        page: Page number
        per_page: Items per page
        
    Returns:
        Paginated query result
    """
    if filters is None:
        filters = {}
    
    query = Order.query
    
    if filters.get('status'):
        query = query.filter_by(status=filters['status'])
    
    if filters.get('user_id'):
        query = query.filter_by(user_id=filters['user_id'])
    
    if filters.get('date_from'):
        query = query.filter(Order.ordered_at >= filters['date_from'])
    
    if filters.get('date_to'):
        query = query.filter(Order.ordered_at <= filters['date_to'])
    
    query = query.order_by(Order.ordered_at.desc())
    
    return query.paginate(page=page, per_page=per_page, error_out=False)
