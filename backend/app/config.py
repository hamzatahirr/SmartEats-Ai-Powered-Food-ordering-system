import os
import logging
from logging.handlers import RotatingFileHandler
from datetime import timedelta


class Config:
    """Base configuration"""
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", os.getenv("SECRET_KEY", "dev-secret-key"))
    SECRET_KEY = JWT_SECRET_KEY  # Keep them synchronized
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB for image uploads
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
    
    # CORS configuration
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "sqlite:///smarteats.db"
    )
    SQLALCHEMY_ECHO = False
    
    # Logging - DEBUG to stdout
    LOG_LEVEL = logging.DEBUG


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    
    # Logging - WARNING to file
    LOG_LEVEL = logging.WARNING
    
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


def setup_logging(app):
    """Configure application logging"""
    log_level_str = app.config.get("LOG_LEVEL", "DEBUG")
    log_level = getattr(logging, log_level_str) if isinstance(log_level_str, str) else logging.DEBUG
    
    # Create logs directory if needed
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(log_dir, exist_ok=True)
    
    # Console handler - for all environments
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    
    # Format includes timestamp, level, module, message
    console_format = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_format)
    
    # File handler - for production
    if not app.debug:
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, "app.log"),
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(console_format)
        app.logger.addHandler(file_handler)
    
    # Add console handler
    app.logger.addHandler(console_handler)
    app.logger.setLevel(log_level)
    
    # Also set werkzeug logger
    logging.getLogger("werkzeug").setLevel(log_level)


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
