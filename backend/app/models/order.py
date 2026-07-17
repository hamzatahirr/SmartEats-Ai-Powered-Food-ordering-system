from datetime import datetime
from app.extensions import db


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    order_id = db.Column(db.String(100), nullable=False, unique=True, index=True)

    status = db.Column(db.String(50), nullable=False, default="pending", index=True)

    subtotal = db.Column(db.Float, nullable=False)
    delivery_fee = db.Column(db.Float, default=0.0)
    tax = db.Column(db.Float, default=0.0)
    total_amount = db.Column(db.Float, nullable=False)

    promo_code = db.Column(db.String(50), nullable=True)
    discount_amount = db.Column(db.Float, default=0.0)

    delivery_address = db.Column(db.Text, nullable=True)
    delivery_city = db.Column(db.String(100), nullable=True)
    delivery_notes = db.Column(db.Text, nullable=True)

    ordered_at = db.Column(db.DateTime, default=datetime.utcnow)
    confirmed_at = db.Column(db.DateTime, nullable=True)
    delivered_at = db.Column(db.DateTime, nullable=True)

    payment_method = db.Column(db.String(50), nullable=True)
    payment_status = db.Column(db.String(50), default="unpaid")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    order_items = db.relationship("OrderItem", backref="order", lazy=True, cascade="all, delete-orphan")

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'confirmed', 'preparing', 'out_for_delivery', 'delivered', 'cancelled')",
            name="check_order_status"
        ),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "orderId": self.order_id,
            "user_id": self.user_id,
            "status": self.status,
            "subtotal": self.subtotal,
            "delivery_fee": self.delivery_fee,
            "tax": self.tax,
            "total_amount": self.total_amount,
            "promo_code": self.promo_code,
            "discount_amount": self.discount_amount,
            "delivery_address": self.delivery_address,
            "delivery_city": self.delivery_city,
            "delivery_notes": self.delivery_notes,
            "ordered_at": self.ordered_at.isoformat() if self.ordered_at else None,
            "confirmed_at": self.confirmed_at.isoformat() if self.confirmed_at else None,
            "delivered_at": self.delivered_at.isoformat() if self.delivered_at else None,
            "payment_method": self.payment_method,
            "payment_status": self.payment_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "items": [item.to_dict() for item in self.order_items],
        }

    def __repr__(self):
        return f"<Order {self.order_id}>"