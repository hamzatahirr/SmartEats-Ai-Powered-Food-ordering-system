from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.middleware.auth import get_current_user, optional_auth
from app.services import chatbot_service
from app.schemas import chat_messages_schema, chat_session_schema, chat_sessions_schema, menu_item_list_schema
from app.utils.response import success_response, error_response, not_found_response, forbidden_response
from app.models import ChatMessage

chatbot_bp = Blueprint("chatbot", __name__)


@chatbot_bp.route("/message", methods=["POST"])
@optional_auth
def send_message():
    """
    Send a message to the chatbot.
    
    Request body:
    {
        "message": "What's good for lunch?",
        "mode": "ask",  // or "build"
        "session_id": 123  // optional - for continuing session
    }
    
    Response:
    {
        "reply": "Here are some lunch recommendations...",
        "parsed_items": [
            {"menu_item": {...}, "type": "recommendation"},
            ...
        ],
        "meal_update": null,  // for build mode
        "meal_complete": false,
        "session_id": 456
    }
    """
    data = request.get_json()
    if not data:
        return error_response("No data provided", 400)
    
    message = data.get('message')
    if not message:
        return error_response("message required", 400)
    
    mode = data.get('mode', 'ask')
    if mode not in ['ask', 'build']:
        return error_response("mode must be 'ask' or 'build'", 400)
    
    session_id = data.get('session_id')
    user = get_current_user()
    user_id = user.id if user else None
    
    try:
        result = chatbot_service.send_message(
            user_id=user_id,
            message=message,
            mode=mode,
            session_id=session_id
        )
    except ValueError as e:
        return error_response(str(e), 400)
    except Exception as e:
        return error_response(f"Failed to process message: {str(e)}", 500)
    
    parsed_items = []
    for item in result.get("parsed_items", []):
        parsed_items.append({
            "menu_item": menu_item_list_schema.dump(item["menu_item"]),
            "type": item.get("type", "recommendation")
        })
    
    return success_response({
        "reply": result["reply"],
        "parsed_items": parsed_items,
        "meal_update": result.get("meal_update"),
        "meal_complete": result.get("meal_complete"),
        "session_id": result["session_id"]
    })


@chatbot_bp.route("/sessions", methods=["GET"])
@jwt_required()
def get_sessions():
    """
    Get user's recent chat sessions.
    
    Query params:
    ?limit=10
    
    Response:
    {
        "sessions": [
            {
                "id": 1,
                "mode": "ask",
                "title": "Chat 2024-01-15 14:30",
                "is_active": true,
                "meal_built": false,
                "message_count": 5,
                "updated_at": "..."
            },
            ...
        ]
    }
    """
    user = get_current_user()
    limit = request.args.get('limit', 10, type=int)
    
    sessions = chatbot_service.get_user_sessions(user.id, limit)
    
    return success_response({"sessions": sessions})


@chatbot_bp.route("/sessions/<int:session_id>/messages", methods=["GET"])
@jwt_required()
def get_session_messages(session_id):
    """
    Get all messages in a session.
    
    Verifies ownership before returning.
    
    Response:
    {
        "session": {...},
        "messages": [
            {"id": 1, "role": "user", "content": "Hi", ...},
            {"id": 2, "role": "assistant", "content": "Hello!", ...},
            ...
        ]
    }
    """
    user = get_current_user()
    
    from app.models import ChatSession
    session = ChatSession.query.get(session_id)
    if not session:
        return not_found_response("Session not found")
    if session.user_id != user.id:
        return forbidden_response("Unauthorized")
    
    messages = ChatMessage.query.filter_by(
        session_id=session_id
    ).order_by(ChatMessage.created_at.asc()).all()
    
    return success_response({
        "session": chat_session_schema.dump(session),
        "messages": chat_messages_schema.dump(messages)
    })


@chatbot_bp.route("/sessions/<int:session_id>/close", methods=["POST"])
@jwt_required()
def close_session(session_id):
    """
    Close a chat session.
    
    Response:
    {
        "message": "Session closed"
    }
    """
    user = get_current_user()
    
    try:
        chatbot_service.close_session(session_id, user.id)
    except ValueError as e:
        return error_response(str(e), 400)
    
    return success_response(message="Session closed")
