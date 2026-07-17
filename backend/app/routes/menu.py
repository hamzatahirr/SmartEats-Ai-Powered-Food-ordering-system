from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.middleware.auth import get_current_user, optional_auth
from app.services import menu_service
from app.schemas import (
    category_schema, categories_schema, 
    menu_item_list_schema, menu_item_detail_schema,
    menu_item_create_schema, menu_item_update_schema,
    CategorySchema
)
from app.utils.response import success_response, error_response, created_response, not_found_response, paginated_response
from app.extensions import db
from app.middleware.auth import admin_required
import os
import uuid
from werkzeug.utils import secure_filename

menu_bp = Blueprint("menu", __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file, prefix="item"):
    """Save uploaded image and return URL"""
    if not file or file.filename == '':
        return None
    
    if not allowed_file(file.filename):
        raise menu_service.MenuServiceError("Invalid file type", 400)
    
    # Check size
    file.seek(0, 2)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > MAX_IMAGE_SIZE:
        raise menu_service.MenuServiceError("File too large. Max 5MB", 400)
    
    # Create upload folder
    upload_folder = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
        'uploads', 'images'
    )
    os.makedirs(upload_folder, exist_ok=True)
    
    # Generate filename
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{prefix}_{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(upload_folder, filename)
    
    file.save(filepath)
    
    return f"/uploads/images/{filename}"


@menu_bp.route("/categories", methods=["GET"])
def get_categories():
    """Get all active categories with item counts"""
    include_inactive = request.args.get('include_inactive', 'false').lower() == 'true'
    categories = menu_service.get_categories(include_inactive=include_inactive)
    
    return success_response(categories_schema.dump(categories))


@menu_bp.route("/items", methods=["GET"])
def get_items():
    """Get paginated menu items with filters"""
    # Parse query parameters
    filters = {}
    
    if request.args.get('category'):
        filters['category_slug'] = request.args.get('category')
    if request.args.get('vegetarian'):
        filters['vegetarian'] = request.args.get('vegetarian').lower() == 'true'
    if request.args.get('vegan'):
        filters['vegan'] = request.args.get('vegan').lower() == 'true'
    if request.args.get('halal'):
        filters['halal'] = request.args.get('halal').lower() == 'true'
    if request.args.get('gluten_free'):
        filters['gluten_free'] = request.args.get('gluten_free').lower() == 'true'
    if request.args.get('price_min'):
        filters['price_min'] = float(request.args.get('price_min'))
    if request.args.get('price_max'):
        filters['price_max'] = float(request.args.get('price_max'))
    if request.args.get('spice_level'):
        filters['spice_level'] = int(request.args.get('spice_level'))
    if request.args.get('search'):
        filters['search'] = request.args.get('search')
    if request.args.get('is_available'):
        filters['is_available'] = request.args.get('is_available').lower() == 'true'
    if request.args.get('sort'):
        filters['sort'] = request.args.get('sort')
    
    # Pagination
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    
    # Get items
    paginated = menu_service.get_items(filters, page, per_page)
    
    # Log category browse if category filter present and user logged in
    user = get_current_user()
    if user and filters.get('category_slug'):
        category = next((c for c in menu_service.get_categories() if c.slug == filters['category_slug']), None)
        if category:
            menu_service.log_activity(
                user.id, 
                'category_browse',
                target_type='category',
                target_id=category.id,
                metadata={'category_slug': filters['category_slug']}
            )
    
    # Serialize
    from app.schemas import paginate
    result = paginate(paginated, menu_item_list_schema)
    
    return paginated_response(
        result["items"],
        result["total"],
        result["page"],
        result["per_page"],
        result["total_pages"]
    )


@menu_bp.route("/items/<int:item_id>", methods=["GET"])
def get_item_detail(item_id):
    """Get single item detail"""
    user = get_current_user()
    
    try:
        item = menu_service.get_item_by_id(item_id)
    except menu_service.MenuServiceError as e:
        return error_response(e.message, e.status_code)
    
    if user:
        menu_service.log_activity(
            user.id,
            'item_view',
            target_type='menu_item',
            target_id=item.id,
            metadata={'item_name': item.name}
        )
    
    return success_response(menu_item_detail_schema.dump(item))


@menu_bp.route("/items/slug/<slug>", methods=["GET"])
def get_item_by_slug(slug):
    """Get single item by slug"""
    try:
        item = menu_service.get_item_by_slug(slug)
    except menu_service.MenuServiceError as e:
        return error_response(e.message, e.status_code)
    
    return success_response(menu_item_detail_schema.dump(item))


@menu_bp.route("/search", methods=["GET"])
def search_items():
    """Search items for autocomplete"""
    query = request.args.get('q', '')
    limit = int(request.args.get('limit', 10))
    
    if len(query) < 2:
        return error_response("Query must be at least 2 characters", 400)
    
    items = menu_service.search_items(query, limit)
    
    user = get_current_user()
    if user:
        menu_service.log_activity(
            user.id,
            'search',
            metadata={'query': query, 'results_count': len(items)}
        )
    
    return success_response(menu_item_list_schema.dump(items, many=True))


# Admin endpoints

@menu_bp.route("/admin/categories", methods=["POST"])
@jwt_required()
@admin_required
def create_category():
    """Create a new category (admin only)"""
    data = request.get_json()
    if not data or not data.get('name'):
        return error_response("Category name is required", 400)
    
    try:
        category = menu_service.create_category(data)
    except Exception as e:
        return error_response(str(e), 400)
    
    return created_response(category_schema.dump(category))


@menu_bp.route("/admin/categories/<int:category_id>", methods=["PUT"])
@jwt_required()
@admin_required
def update_category(category_id):
    """Update a category (admin only)"""
    from app.models import Category
    category = Category.query.get(category_id)
    if not category:
        return not_found_response("Category not found")
    
    data = request.get_json()
    try:
        category = menu_service.update_category(category, data)
    except Exception as e:
        return error_response(str(e), 400)
    
    return success_response(category_schema.dump(category))


@menu_bp.route("/admin/items", methods=["POST"])
@jwt_required()
@admin_required
def create_item():
    """Create a new menu item (admin only)"""
    # Handle multipart form data or JSON
    if request.content_type and 'multipart/form-data' in request.content_type:
        data = {
            'name': request.form.get('name'),
            'description': request.form.get('description'),
            'price': float(request.form.get('price', 0)),
            'category_id': int(request.form.get('category_id', 0)),
            'vegetarian': request.form.get('vegetarian', 'false').lower() == 'true',
            'vegan': request.form.get('vegan', 'false').lower() == 'true',
            'halal': request.form.get('halal', 'false').lower() == 'true',
            'gluten_free': request.form.get('gluten_free', 'false').lower() == 'true',
            'allergens': request.form.get('allergens'),
            'cuisine_tag': request.form.get('cuisine_tag'),
            'spice_level': int(request.form.get('spice_level', 1)),
            'calories': int(request.form.get('calories', 0)) if request.form.get('calories') else None,
            'protein': float(request.form.get('protein', 0)) if request.form.get('protein') else None,
            'carbohydrates': float(request.form.get('carbohydrates', 0)) if request.form.get('carbohydrates') else None,
            'fat': float(request.form.get('fat', 0)) if request.form.get('fat') else None,
        }
        
        if 'image' in request.files:
            image_url = save_image(request.files['image'], 'menu_item')
            if image_url:
                data['image_url'] = image_url
    else:
        data = request.get_json()
    
    if not data or not data.get('name') or not data.get('price') or not data.get('category_id'):
        return error_response("Name, price, and category are required", 400)
    
    try:
        item = menu_service.create_item(data)
    except Exception as e:
        return error_response(str(e), 400)
    
    user = get_current_user()
    if user:
        from app.models import AdminLog
        log = AdminLog(
            admin_id=user.id,
            action="create_menu_item",
            target_type="menu_item",
            target_id=item.id,
            details=f'{{"name": "{item.name}", "price": {item.price}}}'
        )
        db.session.add(log)
        db.session.commit()
    
    return created_response(menu_item_detail_schema.dump(item))


@menu_bp.route("/admin/items/<int:item_id>", methods=["PUT"])
@jwt_required()
@admin_required
def update_item(item_id):
    """Update a menu item (admin only)"""
    item = menu_service.get_item_by_id(item_id)
    
    # Handle multipart or JSON
    if request.content_type and 'multipart/form-data' in request.content_type:
        data = dict(request.form)
        # Convert types
        if 'price' in data:
            data['price'] = float(data['price'])
        if 'category_id' in data:
            data['category_id'] = int(data['category_id'])
        if 'spice_level' in data:
            data['spice_level'] = int(data['spice_level'])
        if 'calories' in data and data['calories']:
            data['calories'] = int(data['calories'])
        if 'protein' in data and data['protein']:
            data['protein'] = float(data['protein'])
        if 'carbohydrates' in data and data['carbohydrates']:
            data['carbohydrates'] = float(data['carbohydrates'])
        if 'fat' in data and data['fat']:
            data['fat'] = float(data['fat'])
        
        bool_fields = ['vegetarian', 'vegan', 'halal', 'gluten_free']
        for field in bool_fields:
            if field in data:
                data[field] = data[field].lower() == 'true'
        
        if 'image' in request.files and request.files['image'].filename:
            image_url = save_image(request.files['image'], 'menu_item')
            if image_url:
                data['image_url'] = image_url
    else:
        data = request.get_json()
    
    try:
        item = menu_service.update_item(item, data)
    except Exception as e:
        return error_response(str(e), 400)
    
    user = get_current_user()
    if user:
        from app.models import AdminLog
        log = AdminLog(
            admin_id=user.id,
            action="update_menu_item",
            target_type="menu_item",
            target_id=item.id,
            details=f'{{"name": "{item.name}"}}'
        )
        db.session.add(log)
        db.session.commit()
    
    return success_response(menu_item_detail_schema.dump(item))


@menu_bp.route("/admin/items/<int:item_id>/deactivate", methods=["POST"])
@jwt_required()
@admin_required
def deactivate_item(item_id):
    """Soft delete a menu item (admin only)"""
    try:
        item = menu_service.get_item_by_id(item_id)
    except menu_service.MenuServiceError as e:
        return error_response(e.message, e.status_code)
    
    item = menu_service.deactivate_item(item)
    
    user = get_current_user()
    if user:
        from app.models import AdminLog
        log = AdminLog(
            admin_id=user.id,
            action="deactivate_menu_item",
            target_type="menu_item",
            target_id=item.id,
            details=f'{{"name": "{item.name}"}}'
        )
        db.session.add(log)
        db.session.commit()
    
    return success_response({"message": "Item deactivated", "item": menu_item_detail_schema.dump(item)})