import logging
from flask import jsonify
from marshmallow import ValidationError


def register_error_handlers(app):
    """Register error handlers for the application"""
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "success": False,
            "error": "Bad request",
            "status": 400
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            "success": False,
            "error": "Unauthorized",
            "status": 401
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            "success": False,
            "error": "Forbidden",
            "status": 403
        }), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "error": "Not found",
            "status": 404
        }), 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "success": False,
            "error": "Method not allowed",
            "status": 405
        }), 405
    
    @app.errorhandler(422)
    def unprocessable(error):
        # Handle marshmallow validation errors
        if isinstance(error, ValidationError):
            field_errors = {}
            for field, messages in error.messages.items():
                if isinstance(messages, list):
                    field_errors[field] = messages[0] if messages else "Invalid value"
                else:
                    field_errors[field] = messages
            
            return jsonify({
                "success": False,
                "error": "Validation failed",
                "errors": field_errors,
                "status": 422
            }), 422
        
        return jsonify({
            "success": False,
            "error": "Unprocessable entity",
            "status": 422
        }), 422
    
    @app.errorhandler(500)
    def internal_error(error):
        # Log the traceback but don't expose in response
        app.logger.error(f"Internal server error: {error}")
        return jsonify({
            "success": False,
            "error": "Internal server error",
            "status": 500
        }), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """Catch-all for any unhandled exceptions"""
        app.logger.error(f"Unhandled exception: {error}", exc_info=True)
        return jsonify({
            "success": False,
            "error": "An unexpected error occurred",
            "status": 500
        }), 500
