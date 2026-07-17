from datetime import datetime
from app.extensions import db


class UserPreference(db.Model):
    __tablename__ = "user_preferences"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)

    vegetarian = db.Column(db.Boolean, default=False)
    vegan = db.Column(db.Boolean, default=False)
    halal = db.Column(db.Boolean, default=False)
    gluten_free = db.Column(db.Boolean, default=False)

    allergens = db.Column(db.String(500), nullable=True)
    preferred_cuisines = db.Column(db.String(500), nullable=True)

    breakfast = db.Column(db.Boolean, default=True)
    lunch = db.Column(db.Boolean, default=True)
    dinner = db.Column(db.Boolean, default=True)

    spice_tolerance = db.Column(db.Integer, default=3)

    budget_min = db.Column(db.Float, nullable=True)
    budget_max = db.Column(db.Float, nullable=True)

    preference_vector = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.CheckConstraint("spice_tolerance >= 1 AND spice_tolerance <= 5", name="check_spice_tolerance"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "vegetarian": self.vegetarian,
            "vegan": self.vegan,
            "halal": self.halal,
            "gluten_free": self.gluten_free,
            "allergens": self.allergens,
            "preferred_cuisines": self.preferred_cuisines,
            "breakfast": self.breakfast,
            "lunch": self.lunch,
            "dinner": self.dinner,
            "spice_tolerance": self.spice_tolerance,
            "budget_min": self.budget_min,
            "budget_max": self.budget_max,
            "preference_vector": self.preference_vector,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<UserPreference user_id={self.user_id}>"