import os
from flask import Flask
from flask_cors import CORS
from app.config import config, setup_logging
from app.extensions import db, migrate, jwt, bcrypt, cors, ma, init_jwt_loader


def create_app(config_name=None):
    """Application factory for Flask app"""
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")
    
    app = Flask(__name__)
    app.config.from_object(config.get(config_name, config["default"]))
    
    # Setup static file serving for uploads
    uploads_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    app.static_folder = uploads_path
    app.static_url_path = '/uploads'
    
    # Setup logging
    setup_logging(app)
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    bcrypt.init_app(app)
    
    # CORS configuration - read from environment variable
    cors_origins = app.config.get("CORS_ORIGINS", ["http://localhost:3000"])
    if isinstance(cors_origins, str):
        cors_origins = [o.strip() for o in cors_origins.split(",")]
    
    cors.init_app(app, resources={
        r"/api/*": {
            "origins": cors_origins,
            "allow_headers": ["Content-Type", "Authorization"],
            "supports_credentials": True,
            "max_age": 3600
        }
    })
    
    ma.init_app(app)
    
    # Initialize JWT loader for token blocklist
    init_jwt_loader(app)
    
    # JWT error handlers for better error messages
    @app.errorhandler(422)
    def handle_jwt_error(error):
        """Handle JWT validation errors with proper JSON response"""
        from flask import jsonify
        error_desc = getattr(error, 'description', str(error))
        if 'token' in str(error_desc).lower() or 'jwt' in str(error_desc).lower():
            return jsonify({
                "success": False,
                "error": "Invalid or expired token",
                "status": 401
            }), 401
        return jsonify({
            "success": False,
            "error": "Unprocessable entity",
            "status": 422
        }), 422
    
    # Import models so SQLAlchemy can see them
    from app import models
    
    # Import schemas to register them with marshmallow
    from app import schemas
    
    # Register blueprints
    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    
    from app.routes.menu import menu_bp
    app.register_blueprint(menu_bp, url_prefix="/api/menu")
    
    from app.routes.order import order_bp
    app.register_blueprint(order_bp, url_prefix="/api/orders")
    
    from app.routes.cart import cart_bp
    app.register_blueprint(cart_bp, url_prefix="/api/cart")
    
    from app.routes.admin_order import admin_order_bp
    app.register_blueprint(admin_order_bp, url_prefix="/api/admin/orders")
    
    from app.routes.review import review_bp
    app.register_blueprint(review_bp, url_prefix="/api/feedback")
    
    from app.routes.admin_review import admin_review_bp
    app.register_blueprint(admin_review_bp, url_prefix="/api/admin/feedback")
    
    from app.routes.profile import profile_bp
    app.register_blueprint(profile_bp, url_prefix="/api/profile")
    
    # Register recommendation blueprints - but don't import if ML deps not available
    try:
        from app.routes.recommendation import recommendation_bp
        app.register_blueprint(recommendation_bp, url_prefix="/api/recommend")
    except ImportError:
        pass
    
    try:
        from app.routes.admin_recommendation import admin_recommendation_bp
        app.register_blueprint(admin_recommendation_bp, url_prefix="/api/admin")
    except ImportError:
        pass
    
    from app.routes.chatbot import chatbot_bp
    app.register_blueprint(chatbot_bp, url_prefix="/api/chat")
    
    from app.routes.admin import admin_bp
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    
    # Register error handlers
    from app.errors.handlers import register_error_handlers
    register_error_handlers(app)
    
    # Register CLI commands
    register_cli_commands(app)
    
    # Create tables if needed
    with app.app_context():
        db.create_all()
    
    @app.route("/api/health")
    def health_check():
        return {"success": True, "data": {"status": "ok", "message": "SmartEats API is running"}}
    
    return app


def register_cli_commands(app):
    """Register Flask CLI commands"""
    import click

    @app.cli.command("seed-db")
    def seed_database():
        """Seed the database with initial data"""
        from app.cli import seed_db
        seed_db()
    
    @app.cli.command("create-admin")
    def create_admin():
        """Create or promote a user to admin"""
        import sys
        
        email = input("Enter admin email: ").strip()
        if not email:
            print("Error: Email is required")
            sys.exit(1)
        
        from app.cli import create_admin_user
        create_admin_user(email)

    @app.cli.command("seed-ml-dataset")
    @click.option("--reset", is_flag=True, help="Delete prior ML seed rows first.")
    def seed_ml_dataset_cli(reset):
        """Seed dummy users/orders/activities for ML training (see scripts/seed_ml_dataset.py)."""
        import json
        from app.seeding.ml_dataset import seed_ml_dataset

        summary = seed_ml_dataset(reset=reset)
        click.echo(click.style(json.dumps(summary, indent=2), fg="green"))
