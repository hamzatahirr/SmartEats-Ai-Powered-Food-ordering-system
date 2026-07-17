from datetime import datetime
from app.extensions import db


class ChatSession(db.Model):
    __tablename__ = "chat_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)

    mode = db.Column(db.String(20), nullable=False, default="ask")
    title = db.Column(db.String(200), nullable=True)
    is_active = db.Column(db.Boolean, default=True)

    extracted_preferences = db.Column(db.Text, nullable=True)
    meal_built = db.Column(db.Boolean, default=False)
    items_added_to_cart = db.Column(db.Integer, default=0)

    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = db.relationship("ChatMessage", backref="session", lazy=True, cascade="all, delete-orphan")

    __table_args__ = (
        db.CheckConstraint("mode IN ('ask', 'build')", name="check_chat_mode"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "mode": self.mode,
            "title": self.title,
            "is_active": self.is_active,
            "extracted_preferences": self.extracted_preferences,
            "meal_built": self.meal_built,
            "items_added_to_cart": self.items_added_to_cart,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<ChatSession user_id={self.user_id} mode={self.mode}>"