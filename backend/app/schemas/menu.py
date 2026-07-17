from app.schemas import ma
from app.models import Category, MenuItem
from marshmallow import Schema, fields, validate


class CategorySchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Category
        load_instance = True
    
    id = fields.Int(dump_only=True)
    name = fields.String(required=True)
    slug = fields.String(required=True)
    description = fields.String(allow_none=True)
    image_url = fields.String(allow_none=True)
    display_order = fields.Int(load_default=0)
    is_active = fields.Bool(load_default=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    # Computed field - item count
    item_count = fields.Method("get_item_count", dump_only=True)
    
    def get_item_count(self, obj):
        return MenuItem.query.filter_by(category_id=obj.id, is_available=True).count()


class CategoryListSchema(ma.SQLAlchemyAutoSchema):
    """Lean schema for category lists"""
    class Meta:
        model = Category
        load_instance = True
        exclude = ("description", "image_url", "created_at", "updated_at")
    
    id = fields.Int(dump_only=True)
    name = fields.String(dump_only=True)
    slug = fields.String(dump_only=True)
    display_order = fields.Int(dump_only=True)
    is_active = fields.Bool(dump_only=True)


class MenuItemListSchema(ma.SQLAlchemyAutoSchema):
    """Schema for menu item list view - lean payload"""
    class Meta:
        model = MenuItem
        load_instance = True
        fields = ("id", "_id", "name", "slug", "description", "price", "image_url", "category_id", "is_available", "avg_rating", "category_name", "category")
    
    id = fields.Int(dump_only=True)
    _id = fields.Int(dump_only=True, data_key="_id")
    name = fields.String(required=True)
    slug = fields.String(required=True)
    description = fields.String()
    price = fields.Float(required=True, validate=validate.Range(min=0))
    image_url = fields.String(allow_none=True)
    category_id = fields.Int()
    is_available = fields.Bool(dump_only=True)
    avg_rating = fields.Float(dump_only=True)
    category_name = fields.Method("get_category_name", dump_only=True)
    category = fields.Nested(CategoryListSchema, dump_only=True)
    
    def get_category_name(self, obj):
        return obj.category.name if obj.category else None


class MenuItemDetailSchema(ma.SQLAlchemyAutoSchema):
    """Schema for single menu item detail view"""
    class Meta:
        model = MenuItem
        load_instance = True
        exclude = ("created_at", "updated_at")
    
    id = fields.Int(dump_only=True)
    _id = fields.Int(dump_only=True, data_key="_id")
    name = fields.String(required=True)
    slug = fields.String(required=True)
    description = fields.String()
    price = fields.Float(required=True, validate=validate.Range(min=0))
    image_url = fields.String(allow_none=True)
    
    # Category
    category_id = fields.Int(dump_only=True)
    
    # Dietary flags
    vegetarian = fields.Bool(dump_only=True)
    vegan = fields.Bool(dump_only=True)
    halal = fields.Bool(dump_only=True)
    gluten_free = fields.Bool(dump_only=True)
    allergens = fields.String(dump_only=True, allow_none=True)
    cuisine_tag = fields.String(dump_only=True, allow_none=True)
    spice_level = fields.Int(dump_only=True)
    
    # Nutritional data
    calories = fields.Int(allow_none=True)
    protein = fields.Float(allow_none=True)
    carbohydrates = fields.Float(allow_none=True)
    fat = fields.Float(allow_none=True)
    
    # Aggregates
    is_available = fields.Bool(dump_only=True)
    avg_rating = fields.Float(dump_only=True)
    total_orders = fields.Int(dump_only=True)


class MenuItemCreateSchema(Schema):
    """Schema for admin creating menu items"""
    name = fields.String(required=True, validate=validate.Length(min=1, max=200))
    slug = fields.String(required=True, validate=validate.Length(min=1, max=200))
    description = fields.String(allow_none=True)
    price = fields.Float(required=True, validate=validate.Range(min=0.01, error="Price must be positive"))
    image_url = fields.String(allow_none=True)
    category_id = fields.Integer(required=True)
    
    # Dietary flags
    vegetarian = fields.Bool(load_default=False)
    vegan = fields.Bool(load_default=False)
    halal = fields.Bool(load_default=False)
    gluten_free = fields.Bool(load_default=False)
    allergens = fields.String(allow_none=True)
    cuisine_tag = fields.String(allow_none=True)
    spice_level = fields.Int(load_default=1, validate=validate.Range(min=1, max=5, error="Spice level must be between 1 and 5"))
    
    # Nutritional data
    calories = fields.Int(allow_none=True, validate=validate.Range(min=0, error="Calories cannot be negative"))
    protein = fields.Float(allow_none=True, validate=validate.Range(min=0))
    carbohydrates = fields.Float(allow_none=True, validate=validate.Range(min=0))
    fat = fields.Float(allow_none=True, validate=validate.Range(min=0))
    
    is_available = fields.Bool(load_default=True)


class MenuItemUpdateSchema(Schema):
    """Schema for admin updating menu items - all fields optional"""
    name = fields.String(validate=validate.Length(min=1, max=200))
    slug = fields.String(validate=validate.Length(min=1, max=200))
    description = fields.String(allow_none=True)
    price = fields.Float(validate=validate.Range(min=0.01, error="Price must be positive"))
    image_url = fields.String(allow_none=True)
    category_id = fields.Integer()
    
    # Dietary flags
    vegetarian = fields.Bool()
    vegan = fields.Bool()
    halal = fields.Bool()
    gluten_free = fields.Bool()
    allergens = fields.String(allow_none=True)
    cuisine_tag = fields.String(allow_none=True)
    spice_level = fields.Int(validate=validate.Range(min=1, max=5, error="Spice level must be between 1 and 5"))
    
    # Nutritional data
    calories = fields.Int(allow_none=True, validate=validate.Range(min=0, error="Calories cannot be negative"))
    protein = fields.Float(allow_none=True, validate=validate.Range(min=0))
    carbohydrates = fields.Float(allow_none=True, validate=validate.Range(min=0))
    fat = fields.Float(allow_none=True, validate=validate.Range(min=0))
    
    is_available = fields.Bool()


category_schema = CategorySchema()
categories_schema = CategorySchema(many=True)
category_list_schema = CategoryListSchema(many=True)
menu_item_list_schema = MenuItemListSchema()
menu_item_detail_schema = MenuItemDetailSchema()
menu_item_create_schema = MenuItemCreateSchema()
menu_item_update_schema = MenuItemUpdateSchema()