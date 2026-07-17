"""
Chatbot Service (Slot Filling Architecture)
"""

import os
import json
import logging
import re
from datetime import datetime
from app.extensions import db
from app.models import ChatSession, MenuItem, Order
from app.ml.predict import get_personalized_recommendations
import google.generativeai as genai

logger = logging.getLogger(__name__)
import traceback

# Configure genai once
api_key = os.getenv("GEMINI_API_KEY", "[ENCRYPTION_KEY]")
model_name = os.getenv("MODEL_NAME", "gemini-2.5-flash-lite")
genai.configure(api_key=api_key)

NLU_EXTRACTION_PROMPT = """You are an NLU engine for a food ordering app.
Extract the user's intent and entities (slots) into JSON.
Intents: "build_meal", "order_status", "general", "recommendation".
Slots: "mood" (e.g., Spicy, Light), "cuisine" (e.g., Italian, Indian), "dietary" (e.g., Vegan, Vegetarian).
Return ONLY valid JSON matching this schema:
{{
  "intent": "string",
  "slots": {{
    "mood": "string or null",
    "cuisine": "string or null",
    "dietary": "string or null"
  }}
}}
User Message: {message}"""

NLG_FOLLOWUP_PROMPT = """You are Foodie, a friendly AI assistant.
The user wants to build a meal. We need to collect: {missing_slots}.
Currently we know: {current_slots}.
Please ask a friendly follow-up question to collect the missing information. Do not suggest any food items yet."""

NLG_PRESENTATION_PROMPT = """You are Foodie. The recommendation engine has selected the following items for the user based on their preferences ({current_slots}):
{recommended_items}

Present these items to the user naturally and enthusiastically as a complete meal suggestion.
CRITICAL: You MUST use the exact [MENU_ITEM: id=X]...[/MENU_ITEM] format for EACH item you recommend. Put ONLY the item's short display name inside the tags — never repeat Name/Price/Description inside the tag, since those are already shown separately in the UI card. Example:
[MENU_ITEM: id=<id>]<short name>[/MENU_ITEM]

Also add [MEAL_COMPLETE] at the end with the total price, and always include the closing [/MEAL_COMPLETE] tag. Example:
[MEAL_COMPLETE]Total: ₹<sum>[/MEAL_COMPLETE]
"""

def extract_nlu(message):
    try:
        model = genai.GenerativeModel(model_name, generation_config={"response_mime_type": "application/json"})
        response = model.generate_content(NLU_EXTRACTION_PROMPT.format(message=message))
        text = response.text.strip()
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            parsed = json.loads(match.group(0))
            print(f"DEBUG NLU Parsed: {parsed}")
            return parsed
        print(f"DEBUG NLU Failed to find JSON in: {text}")
        return {"intent": "general", "slots": {}}
    except Exception as e:
        err_msg = traceback.format_exc()
        logger.error(f"NLU API call failed: {e}\n{err_msg}")
        print(f"ERROR: NLU API call failed: {e}\n{err_msg}")
        # Fallback due to quota limits
        if "build" in message.lower() or "meal" in message.lower():
            return {"intent": "build_meal", "slots": {}}
        return {"intent": "general", "slots": {}}

def generate_nlg(prompt):
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        err_msg = traceback.format_exc()
        logger.error(f"NLG API call failed: {e}\n{err_msg}")
        print(f"ERROR: NLG API call failed: {e}\n{err_msg}")
        return "I'd love to help, but our AI assistant is currently experiencing high traffic (Quota Exceeded). Please try again in a minute!"

def get_or_create_session(user_id, mode, session_id=None):
    if session_id:
        session = ChatSession.query.get(session_id)
        if session and session.user_id == user_id:
            session.mode = mode
            db.session.commit()
            return session
    session = ChatSession(user_id=user_id, mode=mode, title=f"Chat {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}")
    session.extracted_preferences = "{}"
    db.session.add(session)
    db.session.commit()
    return session

def handle_order_status(user_id):
    if not user_id:
        return "You need to be logged in to track your orders. Please log in or sign up first."
        
    recent_orders = (
        Order.query
        .filter_by(user_id=user_id)
        .order_by(Order.ordered_at.desc())
        .limit(3)
        .all()
    )
    if not recent_orders:
        return "You don't have any orders yet! Once you place one, I can help you track it here."
    order_summaries = []
    for order in recent_orders:
        item_names = ", ".join(
            [item.menu_item.name for item in order.order_items if item.menu_item]
        ) if order.order_items else "items"
        order_summaries.append(
            f"Order #{order.order_id}: {item_names} — ₹{order.total_amount}, "
            f"status: {order.status.replace('_', ' ')}"
        )
    orders_text = "\n".join(order_summaries)
    prompt = f"""You are Foodie, a friendly AI assistant. The user asked about their order status.
Here is their recent order data:
{orders_text}

Present this naturally and conversationally. Mention the status clearly for each order. 
Do not invent any details not present above."""
    return generate_nlg(prompt)

def handle_light_recommendation(user_id, current_slots):
    recs = get_personalized_recommendations(user_id, count=2, contextual_filters=current_slots)
    if not recs:
        fallback_items = MenuItem.query.filter_by(is_available=True).limit(2).all()
        recs = [{'menu_item_id': item.id, 'score': 0.0} for item in fallback_items]
    
    rec_texts = []
    for r in recs[:2]:
        item = MenuItem.query.get(r['menu_item_id'])
        if item:
            rec_texts.append(f"ID: {item.id}\nName: {item.name}\nPrice: ₹{item.price}\nDescription: {item.description}")
            
    rec_text = "\n\n".join(rec_texts)
    prompt = f"You are Foodie. The user asked for a quick recommendation. Suggest these 1-2 items briefly based on their preferences ({current_slots}):\n{rec_text}\n\nCRITICAL: You MUST use the exact [MENU_ITEM: id=X]...[/MENU_ITEM] format for EACH item. Put ONLY the item's short display name inside the tags — never repeat Name/Price/Description inside the tag. Example:\n[MENU_ITEM: id=<id>]<short name>[/MENU_ITEM]"
    return generate_nlg(prompt)

def send_message(user_id, message, mode, session_id=None):
    session = get_or_create_session(user_id, mode, session_id)
    
    # Parse NLU
    nlu_data = extract_nlu(message)
    intent = nlu_data.get("intent", "general")
    new_slots = nlu_data.get("slots", {})
    
    # Merge slots
    try:
        current_slots = json.loads(session.extracted_preferences or "{}")
    except:
        current_slots = {}
        
    print(f"DEBUG: Before merge, current_slots: {current_slots}")
    print(f"DEBUG: New slots from NLU: {new_slots}")
        
    for k, v in new_slots.items():
        if v:
            current_slots[k] = v
            
    print(f"DEBUG: After merge, current_slots: {current_slots}")
            
    session.extracted_preferences = json.dumps(current_slots)
    db.session.commit()
    
    reply_text = ""
    
    # mode from frontend is authoritative and must never be overridden by NLU-detected intent;
    # NLU intent only sub-routes behavior WITHIN ask mode.
    if mode == "build":
        required_slots = ["mood", "cuisine", "dietary"]
        missing_slots = [s for s in required_slots if s not in current_slots or not current_slots[s]]
        
        if missing_slots:
            prompt = NLG_FOLLOWUP_PROMPT.format(missing_slots=", ".join(missing_slots), current_slots=json.dumps(current_slots))
            reply_text = generate_nlg(prompt)
        else:
            # All slots filled, call SVD with contextual filters from chat!
            recs = get_personalized_recommendations(user_id, count=10, contextual_filters=current_slots)
            
            # Fallback if recommendations are empty
            if not recs:
                fallback_items = MenuItem.query.filter_by(is_available=True).limit(3).all()
                recs = [{'menu_item_id': item.id, 'score': 0.0} for item in fallback_items]
            
            # Provide full details to LLM to prevent hallucinations
            rec_texts = []
            for r in recs[:3]: # Limit to top 3 to keep prompt reasonable
                item = MenuItem.query.get(r['menu_item_id'])
                if item:
                    rec_texts.append(f"ID: {item.id}\nName: {item.name}\nPrice: ₹{item.price}\nDescription: {item.description}")
            
            rec_text = "\n\n".join(rec_texts)
            prompt = NLG_PRESENTATION_PROMPT.format(current_slots=json.dumps(current_slots), recommended_items=rec_text)
            print(f"DEBUG: Recommendation text to LLM:\n{rec_text}")
            reply_text = generate_nlg(prompt)
            print(f"DEBUG: LLM Reply:\n{reply_text}")
            session.meal_built = True
            db.session.commit()
    elif mode == "ask":
        if intent == "order_status":
            reply_text = handle_order_status(user_id)
        elif intent == "recommendation":
            reply_text = handle_light_recommendation(user_id, current_slots)
        else:
            # General fallback
            prompt = f"The user said: {message}. Respond politely as Foodie."
            reply_text = generate_nlg(prompt)
    else:
        # General fallback for any unknown mode
        prompt = f"The user said: {message}. Respond politely as Foodie."
        reply_text = generate_nlg(prompt)
        
    # Extract blocks for frontend and deduplicate
    items = []
    seen_ids = set()
    item_pattern = r'\[MENU_ITEM:\s*id=(\d+)\](.*?)\[/MENU_ITEM\]'
    for match in re.finditer(item_pattern, reply_text, re.DOTALL):
        item_id = int(match.group(1))
        if item_id not in seen_ids:
            items.append({"menu_item_id": item_id, "type": "recommendation"})
            seen_ids.add(item_id)
            
    def replace_menu_item(match):
        content = match.group(2)
        # If it's a big block with details, strip it entirely. Otherwise keep the inline text.
        if "Name:" in content or "Price:" in content:
            return ""
        return content.strip()
        
    clean_text = re.sub(item_pattern, replace_menu_item, reply_text, flags=re.DOTALL)
    clean_text = re.sub(r'\[MEAL_COMPLETE\].*?\[/MEAL_COMPLETE\]', '', clean_text, flags=re.DOTALL)
    clean_text = re.sub(r'\[MEAL_COMPLETE\].*$', '', clean_text, flags=re.DOTALL).strip()
    
    item_objects = []
    for item in items:
        menu_item = MenuItem.query.get(item["menu_item_id"])
        if menu_item:
            item_objects.append({"menu_item": menu_item, "type": item["type"]})
    print(f"DEBUG : parsed items from backend: {item_objects}")
    return {
        "reply": clean_text,
        "parsed_items": item_objects,
        "meal_update": {"complete": session.meal_built},
        "meal_complete": session.meal_built,
        "session_id": session.id
    }

def get_user_sessions(user_id, limit=10):
    sessions = ChatSession.query.filter_by(user_id=user_id).order_by(ChatSession.updated_at.desc()).limit(limit).all()
    return [s.to_dict() for s in sessions]

def close_session(session_id, user_id):
    session = ChatSession.query.get(session_id)
    if session and session.user_id == user_id:
        session.is_active = False
        db.session.commit()
        return True
    return False
