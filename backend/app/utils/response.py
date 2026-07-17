"""
Response helper module for standardized API responses.

Provides consistent wrapper shape on every response:
- success: boolean
- data: primary response data
- message: optional success message
- error: error message (for errors only)
- errors: field-level validation errors (for 422 only)
"""

from flask import jsonify


def success_response(data=None, message=None, status_code=200):
    """
    Standard successful response.
    
    Args:
        data: Response data (dict, list, or primitive)
        message: Optional success message
        status_code: HTTP status code
        
    Returns:
        Flask jsonify response
    """
    response = {
        "success": True,
    }
    
    if data is not None:
        response["data"] = data
    
    if message:
        response["message"] = message
    
    return jsonify(response), status_code


def error_response(error_message, status_code=400, field_errors=None):
    """
    Standard error response.
    
    Args:
        error_message: Main error message
        status_code: HTTP status code
        field_errors: Dict of field-level errors for validation
        
    Returns:
        Flask jsonify response
    """
    response = {
        "success": False,
        "error": error_message,
    }
    
    if field_errors:
        response["errors"] = field_errors
    
    return jsonify(response), status_code


def paginated_response(data, total, page, per_page, pages):
    """
    Standard paginated response.
    
    Args:
        data: List of items for current page
        total: Total number of items
        page: Current page number
        per_page: Items per page
        pages: Total number of pages
        
    Returns:
        Flask jsonify response
    """
    return jsonify({
        "success": True,
        "data": data,
        "pagination": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": pages
        }
    })


def created_response(data, message="Created successfully"):
    """
    Response for resource creation (201).
    
    Args:
        data: Created resource data
        message: Success message
        
    Returns:
        Flask jsonify response
    """
    return success_response(data, message, 201)


def not_found_response(message="Resource not found"):
    """
    404 response.
    """
    return error_response(message, 404)


def unauthorized_response(message="Unauthorized"):
    """
    401 response.
    """
    return error_response(message, 401)


def forbidden_response(message="Forbidden"):
    """
    403 response.
    """
    return error_response(message, 403)


def validation_error_response(field_errors):
    """
    422 response with field-level validation errors.
    
    Args:
        field_errors: Dict mapping field names to error messages
        
    Returns:
        Flask jsonify response
    """
    return error_response("Validation failed", 422, field_errors)
