from app.schemas import ma
from app.models import Review
from marshmallow import Schema, fields, validate


class ReviewCreateSchema(Schema):
    """Schema for creating a review"""
    menu_item_id = fields.Integer(
        required=True,
        validate=validate.Range(min=1, error="Valid menu item is required")
    )
    rating = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=5, error="Rating must be between 1 and 5")
    )
    title = fields.String(allow_none=True, validate=validate.Length(max=200))
    comment = fields.String(allow_none=True)


class ReviewSchema(ma.SQLAlchemyAutoSchema):
    """Read schema for reviews - nests author info"""
    class Meta:
        model = Review
        load_instance = True
    
    id = fields.Int(dump_only=True)
    user_id = fields.Int(dump_only=True)
    menu_item_id = fields.Int(dump_only=True)
    order_id = fields.Int(dump_only=True, allow_none=True)
    rating = fields.Int(dump_only=True)
    title = fields.String(dump_only=True, allow_none=True)
    comment = fields.String(dump_only=True, allow_none=True)
    sentiment_score = fields.Float(dump_only=True, allow_none=True)
    is_approved = fields.Bool(dump_only=True)
    is_flagged = fields.Bool(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    
    # Nested author info for frontend display - using lazy string reference to avoid circular import
    author = fields.Nested("UserPublicSchema", dump_only=True, attribute="user")


review_create_schema = ReviewCreateSchema()
review_schema = ReviewSchema()
reviews_schema = ReviewSchema(many=True)