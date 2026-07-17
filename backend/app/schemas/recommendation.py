from app.schemas import ma
from app.models import Recommendation
from marshmallow import fields


class RecommendationSchema(ma.SQLAlchemyAutoSchema):
    """Schema for recommendations - nests full menu item"""
    class Meta:
        model = Recommendation
        load_instance = True
        exclude = ("id", "user_id")
    
    id = fields.Int(dump_only=True)
    menu_item_id = fields.Int(dump_only=True)
    score = fields.Float(dump_only=True)
    rank = fields.Int(dump_only=True)
    reason = fields.String(dump_only=True, allow_none=True)
    strategy = fields.String(dump_only=True, allow_none=True)
    model_version = fields.String(dump_only=True, allow_none=True)
    
    was_shown = fields.Bool(dump_only=True)
    was_clicked = fields.Bool(dump_only=True)
    was_ordered = fields.Bool(dump_only=True)
    
    generated_at = fields.DateTime(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    # Full menu item nested - React recommendation strip renders full food card
    menu_item = fields.Nested("MenuItemListSchema", dump_only=True, attribute="menu_item")


recommendation_schema = RecommendationSchema()
recommendations_schema = RecommendationSchema(many=True)