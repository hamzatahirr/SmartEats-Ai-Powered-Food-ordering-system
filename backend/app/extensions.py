from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from flask_marshmallow import Marshmallow

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
bcrypt = Bcrypt()
cors = CORS()
ma = Marshmallow()


def init_jwt_loader(app):
    """Initialize JWT loader callback to check token blocklist"""
    from flask import jsonify
    from app.models import TokenBlocklist
    
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        jti = jwt_payload.get("jti")
        if jti:
            token = TokenBlocklist.query.filter_by(jti=jti).first()
            return token is not None
        return False
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error_string):
        app.logger.warning(f"Invalid JWT token: {error_string}")
        return jsonify({
            "success": False,
            "error": "Invalid token",
            "status": 401
        }), 401
    
    @jwt.unauthorized_loader
    def unauthorized_callback(error_string):
        app.logger.warning(f"Unauthorized access attempt: {error_string}")
        return jsonify({
            "success": False,
            "error": "Authorization required",
            "status": 401
        }), 401