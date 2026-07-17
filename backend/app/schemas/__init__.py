from flask_marshmallow import Marshmallow
from marshmallow import Schema, fields, post_dump
from typing import List, Any

ma = Marshmallow()


def paginate(paginated_query, schema_instance):
    """
    Transform a SQLAlchemy paginated query into a consistent dictionary.
    
    Args:
        paginated_query: SQLAlchemy paginated result (from query.paginate())
        schema_instance: Marshmallow schema instance to serialize items
        
    Returns:
        Dictionary with: items, total, page, per_page, total_pages, has_next, has_prev
    """
    items = schema_instance.dump(paginated_query.items, many=True)
    
    return {
        "items": items,
        "total": paginated_query.total,
        "page": paginated_query.page,
        "per_page": paginated_query.per_page,
        "total_pages": paginated_query.pages,
        "has_next": paginated_query.has_next,
        "has_prev": paginated_query.has_prev,
    }


# Import all schemas
from app.schemas.user import (
    user_preference_schema,
    user_preferences_schema,
    user_public_schema,
    user_private_schema,
    user_registration_schema,
    user_login_schema,
    user_profile_update_schema,
    UserPreferenceSchema,
    UserPublicSchema,
    UserPrivateSchema,
    UserRegistrationSchema,
    UserLoginSchema,
    UserProfileUpdateSchema,
)

from app.schemas.menu import (
    category_schema,
    categories_schema,
    category_list_schema,
    menu_item_list_schema,
    menu_item_detail_schema,
    menu_item_create_schema,
    menu_item_update_schema,
    CategorySchema,
    MenuItemListSchema,
    MenuItemDetailSchema,
    MenuItemCreateSchema,
    MenuItemUpdateSchema,
)

from app.schemas.order import (
    order_item_schema,
    order_list_schema,
    order_detail_schema,
    order_create_schema,
    order_schema,
    orders_schema,
    OrderItemSchema,
    OrderListSchema,
    OrderDetailSchema,
    OrderCreateSchema,
)

from app.schemas.review import (
    review_create_schema,
    review_schema,
    reviews_schema,
    ReviewCreateSchema,
    ReviewSchema,
)

from app.schemas.recommendation import (
    recommendation_schema,
    recommendations_schema,
    RecommendationSchema,
)

from app.schemas.cart import (
    cart_item_schema,
    cart_items_schema,
    cart_item_create_schema,
    CartItemSchema,
    CartItemCreateSchema,
)

from app.schemas.chat import (
    chat_message_schema,
    chat_messages_schema,
    chat_message_create_schema,
    chat_session_schema,
    chat_sessions_schema,
    ChatMessageSchema,
    ChatMessageCreateSchema,
    ChatSessionSchema,
)

__all__ = [
    "ma",
    "paginate",
    # User schemas
    "user_preference_schema",
    "user_preferences_schema",
    "user_public_schema",
    "user_private_schema",
    "user_registration_schema",
    "user_login_schema",
    "user_profile_update_schema",
    "UserPreferenceSchema",
    "UserPublicSchema",
    "UserPrivateSchema",
    "UserRegistrationSchema",
    "UserLoginSchema",
    "UserProfileUpdateSchema",
    # Menu schemas
    "category_schema",
    "categories_schema",
    "category_list_schema",
    "menu_item_list_schema",
    "menu_item_detail_schema",
    "menu_item_create_schema",
    "menu_item_update_schema",
    "CategorySchema",
    "MenuItemListSchema",
    "MenuItemDetailSchema",
    "MenuItemCreateSchema",
    "MenuItemUpdateSchema",
    # Order schemas
    "order_item_schema",
    "order_list_schema",
    "order_detail_schema",
    "order_create_schema",
    "order_schema",
    "orders_schema",
    "OrderItemSchema",
    "OrderListSchema",
    "OrderDetailSchema",
    "OrderCreateSchema",
    # Review schemas
    "review_create_schema",
    "review_schema",
    "reviews_schema",
    "ReviewCreateSchema",
    "ReviewSchema",
    # Recommendation schemas
    "recommendation_schema",
    "recommendations_schema",
    "RecommendationSchema",
    # Cart schemas
    "cart_item_schema",
    "cart_items_schema",
    "cart_item_create_schema",
    "CartItemSchema",
    "CartItemCreateSchema",
    # Chat schemas
    "chat_message_schema",
    "chat_messages_schema",
    "chat_message_create_schema",
    "chat_session_schema",
    "chat_sessions_schema",
    "ChatMessageSchema",
    "ChatMessageCreateSchema",
    "ChatSessionSchema",
]