import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

class Config:
    """Base configuration"""
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", 
        "sqlite:///bookstore.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-to-a-secure-random-key")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-to-a-secure-random-jwt-key")
    
    # AI Configuration
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    
    # Admin Configuration
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@example.com")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "change-this-password")


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


# Select configuration based on environment
config_env = os.getenv("FLASK_ENV", "development")
if config_env == "production":
    app_config = ProductionConfig
elif config_env == "testing":
    app_config = TestingConfig
else:
    app_config = DevelopmentConfig

