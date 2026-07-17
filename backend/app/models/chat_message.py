from datetime import datetime
from app.extensions import db


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("chat_sessions.id"), nullable=False, index=True)

    role = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)

    intent_detected = db.Column(db.String(100), nullable=True)
    entities_extracted = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.CheckConstraint("role IN ('user', 'assistant')", name="check_message_role"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "role": self.role,
            "content": self.content,
            "intent_detected": self.intent_detected,
            "entities_extracted": self.entities_extracted,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f"<ChatMessage session_id={self.session_id} role={self.role}>"