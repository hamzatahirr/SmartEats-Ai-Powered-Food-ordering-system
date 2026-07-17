from datetime import datetime
from app.extensions import db


class MenuItem(db.Model):
    __tablename__ = "menu_items"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), nullable=False, unique=True, index=True)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)
    image_url = db.Column(db.String(500), nullable=True)

    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True)

    vegetarian = db.Column(db.Boolean, default=False)
    vegan = db.Column(db.Boolean, default=False)
    halal = db.Column(db.Boolean, default=False)
    gluten_free = db.Column(db.Boolean, default=False)
    allergens = db.Column(db.String(500), nullable=True)
    cuisine_tag = db.Column(db.String(100), nullable=True)
    spice_level = db.Column(db.Integer, default=1)

    calories = db.Column(db.Integer, nullable=True)
    protein = db.Column(db.Float, nullable=True)
    carbohydrates = db.Column(db.Float, nullable=True)
    fat = db.Column(db.Float, nullable=True)

    is_available = db.Column(db.Boolean, default=True, index=True)
    avg_rating = db.Column(db.Float, default=0.0)
    total_orders = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    order_items = db.relationship("OrderItem", backref="menu_item", lazy=True)
    reviews = db.relationship("Review", backref="menu_item", lazy=True)

    __table_args__ = (
        db.CheckConstraint("spice_level >= 1 AND spice_level <= 5", name="check_spice_level"),
    )

    def to_dict(self):
        return {
            "_id": self.id,
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "desc": self.description,
            "price": self.price,
            "image": self.image_url,
            "category_id": self.category_id,
            "vegetarian": self.vegetarian,
            "vegan": self.vegan,
            "halal": self.halal,
            "gluten_free": self.gluten_free,
            "allergens": self.allergens,
            "cuisine_tag": self.cuisine_tag,
            "spice_level": self.spice_level,
            "calories": self.calories,
            "protein": self.protein,
            "carbohydrates": self.carbohydrates,
            "fat": self.fat,
            "is_available": self.is_available,
            "avg_rating": self.avg_rating,
            "total_orders": self.total_orders,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<MenuItem {self.name}>"