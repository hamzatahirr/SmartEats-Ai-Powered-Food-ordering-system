import re
import unicodedata


def slugify(text, model_class=None, field_name='slug'):
    """
    Convert any string to a URL-friendly slug.
    
    Args:
        text: The text to convert
        model_class: Optional SQLAlchemy model class to check uniqueness
        field_name: The field name to check for uniqueness (default: 'slug')
        
    Returns:
        Clean slug string
    """
    # Normalize unicode characters
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('utf-8')
    
    # Convert to lowercase
    text = text.lower()
    
    # Replace spaces and special characters with hyphens
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    
    # Strip leading/trailing hyphens
    text = text.strip('-')
    
    # If model provided, check uniqueness and append suffix if needed
    if model_class and text:
        from app.extensions import db
        
        # Check if exists
        existing = model_class.query.filter_by(**{field_name: text}).first()
        if existing:
            # Find a unique suffix
            counter = 1
            while True:
                new_slug = f"{text}-{counter}"
                if not model_class.query.filter_by(**{field_name: new_slug}).first():
                    return new_slug
                counter += 1
    
    return text