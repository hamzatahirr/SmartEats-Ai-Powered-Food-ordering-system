from app.models import CartItem, MenuItem
from app.extensions import db

class CartServiceError(Exception):
    def __init__(self, message, status_code=400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def get_user_cart(user_id):
    """Get all cart items for a user"""
    return CartItem.query.filter_by(user_id=user_id).all()


def add_to_cart(user_id, menu_item_id, quantity=1):
    """Add item to cart or update quantity if already exists"""
    existing_item = CartItem.query.filter_by(
        user_id=user_id,
        menu_item_id=menu_item_id
    ).first()
    
    if existing_item:
        existing_item.quantity += quantity
    else:
        menu_item = MenuItem.query.get(menu_item_id)
        if not menu_item:
            raise CartServiceError("Menu item not found", 404)
        
        new_item = CartItem(
            user_id=user_id,
            menu_item_id=menu_item_id,
            quantity=quantity
        )
        db.session.add(new_item)
    
    db.session.commit()
    return True


def update_cart_item(user_id, item_id, quantity):
    """Update cart item quantity"""
    cart_item = CartItem.query.filter_by(
        id=item_id,
        user_id=user_id
    ).first()
    
    if not cart_item:
        raise CartServiceError("Cart item not found", 404)
    
    if quantity <= 0:
        db.session.delete(cart_item)
    else:
        cart_item.quantity = quantity
    
    db.session.commit()
    return True


def remove_from_cart(user_id, item_id):
    """Remove item from cart"""
    cart_item = CartItem.query.filter_by(
        id=item_id,
        user_id=user_id
    ).first()
    
    if not cart_item:
        raise CartServiceError("Cart item not found", 404)
    
    db.session.delete(cart_item)
    db.session.commit()
    return True


def clear_cart(user_id):
    """Clear all items from user's cart"""
    CartItem.query.filter_by(user_id=user_id).delete()
    db.session.commit()
    return True


def get_cart_total(user_id):
    """Calculate cart total"""
    items = get_user_cart(user_id)
    total = 0
    for item in items:
        if item.menu_item:
            total += item.menu_item.price * item.quantity
    return total
