from app.schemas import ma
from app.models import ChatSession, ChatMessage
from marshmallow import Schema, fields, validate


class ChatMessageSchema(ma.SQLAlchemyAutoSchema):
    """Schema for chat messages"""
    class Meta:
        model = ChatMessage
        load_instance = True
        exclude = ("id",)
    
    id = fields.Int(dump_only=True)
    session_id = fields.Int(dump_only=True)
    role = fields.String(dump_only=True)
    content = fields.String(dump_only=True)
    intent_detected = fields.String(dump_only=True, allow_none=True)
    entities_extracted = fields.String(dump_only=True, allow_none=True)
    created_at = fields.DateTime(dump_only=True)


class ChatMessageCreateSchema(Schema):
    """Schema for creating chat messages"""
    content = fields.String(
        required=True,
        validate=validate.Length(min=1, max=5000, error="Message content is required and must be under 5000 characters")
    )
    session_id = fields.Integer(allow_none=True)  # Optional for first message
    mode = fields.String(
        required=True,
        validate=validate.OneOf(["ask", "build"], error="Mode must be 'ask' or 'build'")
    )
    intent_detected = fields.String(allow_none=True)
    entities_extracted = fields.String(allow_none=True)


class ChatSessionSchema(ma.SQLAlchemyAutoSchema):
    """Schema for chat session"""
    class Meta:
        model = ChatSession
        load_instance = True
        exclude = ("id",)
    
    id = fields.Int(dump_only=True)
    user_id = fields.Int(dump_only=True)
    mode = fields.String(dump_only=True)
    title = fields.String(dump_only=True, allow_none=True)
    is_active = fields.Bool(dump_only=True)
    extracted_preferences = fields.String(dump_only=True, allow_none=True)
    meal_built = fields.Bool(dump_only=True)
    items_added_to_cart = fields.Int(dump_only=True)
    started_at = fields.DateTime(dump_only=True)
    ended_at = fields.DateTime(dump_only=True, allow_none=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    # Nested messages for session history
    messages = fields.Nested(ChatMessageSchema, many=True, dump_only=True)


chat_message_schema = ChatMessageSchema()
chat_messages_schema = ChatMessageSchema(many=True)
chat_message_create_schema = ChatMessageCreateSchema()
chat_session_schema = ChatSessionSchema()
chat_sessions_schema = ChatSessionSchema(many=True)