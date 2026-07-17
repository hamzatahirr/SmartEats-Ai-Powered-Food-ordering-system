from app.schemas import ma
from app.models import Order, OrderItem
from marshmallow import Schema, fields, validate, validates_schema, ValidationError


class OrderItemSchema(ma.SQLAlchemyAutoSchema):
    """Order item schema - captures snapshot fields, not live lookups"""
    class Meta:
        model = OrderItem
        load_instance = True
        exclude = ("id", "order_id", "created_at", "updated_at")
    
    menu_item_id = fields.Int(dump_only=True)
    item_name = fields.String(dump_only=True)
    item_image_url = fields.String(dump_only=True, allow_none=True)
    unit_price = fields.Float(dump_only=True)
    quantity = fields.Int(dump_only=True)
    subtotal = fields.Float(dump_only=True)
    special_instructions = fields.String(dump_only=True, allow_none=True)


class OrderListSchema(ma.SQLAlchemyAutoSchema):
    """Lean schema for order list view (orders page)"""
    class Meta:
        model = Order
        load_instance = True
        include_fk = True
        exclude = ("user_id", "created_at", "updated_at")
    
    id = fields.Int(dump_only=True)
    orderId = fields.String(dump_only=True, data_key="orderId")
    status = fields.String(dump_only=True)
    subtotal = fields.Float(dump_only=True)
    delivery_fee = fields.Float(dump_only=True)
    tax = fields.Float(dump_only=True)
    total_amount = fields.Float(dump_only=True)
    promo_code = fields.String(dump_only=True, allow_none=True)
    discount_amount = fields.Float(dump_only=True)
    delivery_address = fields.String(dump_only=True, allow_none=True)
    delivery_city = fields.String(dump_only=True, allow_none=True)
    delivery_notes = fields.String(dump_only=True, allow_none=True)
    ordered_at = fields.DateTime(dump_only=True, data_key="orderedAt")
    payment_method = fields.String(dump_only=True, allow_none=True)
    payment_status = fields.String(dump_only=True)
    confirmed_at = fields.DateTime(dump_only=True, allow_none=True)
    delivered_at = fields.DateTime(dump_only=True, allow_none=True)
    
    def get_items(self, order):
        return [OrderItemSchema().dump(item) for item in order.order_items]
    
    def get_user(self, order):
        if order.user:
            return {
                "id": order.user.id,
                "email": order.user.email,
                "username": order.user.username
            }
        return None
    
    items = fields.Method("get_items", dump_only=True)
    user = fields.Method("get_user", dump_only=True)


class OrderDetailSchema(ma.SQLAlchemyAutoSchema):
    """Full order detail schema with nested items"""
    class Meta:
        model = Order
        load_instance = True
        exclude = ("created_at", "updated_at")
    
    id = fields.Int(dump_only=True)
    orderId = fields.String(dump_only=True, data_key="orderId")
    user_id = fields.Int(dump_only=True)
    status = fields.String(dump_only=True)
    
    subtotal = fields.Float(dump_only=True)
    delivery_fee = fields.Float(dump_only=True)
    tax = fields.Float(dump_only=True)
    total_amount = fields.Float(dump_only=True)
    
    promo_code = fields.String(dump_only=True, allow_none=True)
    discount_amount = fields.Float(dump_only=True)
    
    delivery_address = fields.String(dump_only=True, allow_none=True)
    delivery_city = fields.String(dump_only=True, allow_none=True)
    delivery_notes = fields.String(dump_only=True, allow_none=True)
    
    ordered_at = fields.DateTime(dump_only=True, data_key="orderedAt")
    confirmed_at = fields.DateTime(dump_only=True, allow_none=True)
    delivered_at = fields.DateTime(dump_only=True, allow_none=True)
    
    payment_method = fields.String(dump_only=True, allow_none=True)
    payment_status = fields.String(dump_only=True)
    
    items = fields.Nested(OrderItemSchema, many=True, dump_only=True)
    user = fields.Method("get_user", dump_only=True)

    def get_user(self, order):
        if order.user:
            return {
                "id": order.user.id,
                "email": order.user.email,
                "username": order.user.username
            }
        return None


class OrderItemCreateSchema(Schema):
    """Schema for individual order items in creation"""
    menu_item_id = fields.Integer(required=True, validate=validate.Range(min=1))
    quantity = fields.Integer(required=True, validate=validate.Range(min=1, error="Quantity must be at least 1"))
    special_instructions = fields.String(allow_none=True)


class OrderCreateSchema(Schema):
    """Schema for creating an order - validates items, delivery, payment"""
    
    # Items - using nested schema
    items = fields.List(
        fields.Nested(OrderItemCreateSchema),
        required=True,
        validate=validate.Length(min=1, error="Order must contain at least one item")
    )
    
    # Delivery info
    delivery_address = fields.String(
        required=True,
        error_messages={"required": "Delivery address is required"},
        validate=validate.Length(min=1)
    )
    delivery_city = fields.String(allow_none=True)
    delivery_notes = fields.String(allow_none=True)
    
    # Payment
    payment_method = fields.String(
        required=True,
        error_messages={"required": "Payment method is required"}
    )
    
    # Optional promo code
    promo_code = fields.String(allow_none=True)
    
    @validates_schema
    def validate_payment_method(self, data, **kwargs):
        valid_methods = ["COD", "CARD"]
        if data.get("payment_method") and data.get("payment_method") not in valid_methods:
            raise ValidationError("Payment method must be one of: COD, CARD")


order_item_schema = OrderItemSchema()
order_list_schema = OrderListSchema()
order_detail_schema = OrderDetailSchema()
order_create_schema = OrderCreateSchema()

order_schema = OrderDetailSchema()
orders_schema = OrderListSchema(many=True)