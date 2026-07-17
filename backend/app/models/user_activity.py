from datetime import datetime
from app.extensions import db


class UserActivity(db.Model):
    __tablename__ = "user_activities"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    activity_type = db.Column(db.String(50), nullable=False, index=True)

    target_type = db.Column(db.String(50), nullable=True)
    target_id = db.Column(db.Integer, nullable=True)

    session_id = db.Column(db.String(100), nullable=True, index=True)

    meta_data = db.Column(db.Text, nullable=True)

    ip_address = db.Column(db.String(50), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (
        db.CheckConstraint(
            "activity_type IN ('page_view', 'item_view', 'item_click', 'add_to_cart', 'remove_from_cart', "
            "'search', 'category_browse', 'recommendation_click', 'recommendation_order', "
            "'chat_interaction', 'order_placed', 'review_submitted', 'login')",
            name="check_activity_type"
        ),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "activity_type": self.activity_type,
            "target_type": self.target_type,
            "target_id": self.target_id,
            "session_id": self.session_id,
            "meta_data": self.meta_data,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f"<UserActivity user_id={self.user_id} type={self.activity_type}>"