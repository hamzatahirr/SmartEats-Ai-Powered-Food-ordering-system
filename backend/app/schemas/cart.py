from app.schemas import ma
from app.models import CartItem
from marshmallow import Schema, fields, validate, validate


class CartItemSchema(ma.SQLAlchemyAutoSchema):
    """Schema for cart items"""
    class Meta:
        model = CartItem
        load_instance = True
        exclude = ("id", "user_id", "created_at", "updated_at")
    
    menu_item_id = fields.Int(dump_only=True)
    quantity = fields.Int(dump_only=True)
    
    # Nested product object - matches frontend expectation
    product = fields.Nested("MenuItemListSchema", dump_only=True, attribute="menu_item")


class CartItemCreateSchema(Schema):
    """Schema for adding items to cart"""
    menu_item_id = fields.Integer(required=True)
    quantity = fields.Integer(required=True, validate=validate.Range(min=1))
    
    # Alternative: accept full product object from frontend
    product = fields.Dict(allow_none=True)


cart_item_schema = CartItemSchema()
cart_items_schema = CartItemSchema(many=True)
cart_item_create_schema = CartItemCreateSchema()