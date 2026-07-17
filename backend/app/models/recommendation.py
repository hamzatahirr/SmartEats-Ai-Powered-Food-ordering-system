from datetime import datetime
from app.extensions import db


class Recommendation(db.Model):
    __tablename__ = "recommendations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_items.id"), nullable=False, index=True)

    score = db.Column(db.Float, nullable=False)
    rank = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(500), nullable=True)
    strategy = db.Column(db.String(50), nullable=True)  # 'collaborative' or 'cold_start'
    model_version = db.Column(db.String(50), nullable=True)

    was_shown = db.Column(db.Boolean, default=False)
    was_clicked = db.Column(db.Boolean, default=False)
    was_ordered = db.Column(db.Boolean, default=False)

    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.CheckConstraint("score >= 0 AND score <= 100", name="check_recommendation_score"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "menu_item_id": self.menu_item_id,
            "score": self.score,
            "rank": self.rank,
            "reason": self.reason,
            "strategy": self.strategy,
            "model_version": self.model_version,
            "was_shown": self.was_shown,
            "was_clicked": self.was_clicked,
            "was_ordered": self.was_ordered,
            "generated_at": self.generated_at.isoformat() if self.generated_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<Recommendation user_id={self.user_id} menu_item_id={self.menu_item_id} rank={self.rank}>"