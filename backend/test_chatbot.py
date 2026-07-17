import json
from app import create_app
from app.services.chatbot_service import send_message
from app.routes.chatbot import menu_item_list_schema
from app.models import ChatSession

app = create_app()
with app.app_context():
    user_id = 1
    
    print("\n--- SENDING MESSAGE ---")
    msg1 = "i am in light mood, and want Mexican ciuisine and something low-carb"
    result = send_message(user_id, msg1, "build")
    print("Raw Result:", result)
    
    parsed_items = []
    for item in result.get("parsed_items", []):
        parsed_items.append({
            "menu_item": menu_item_list_schema.dump(item["menu_item"]),
            "type": item.get("type", "recommendation")
        })
    print("Parsed Items mapped:", parsed_items)
    
