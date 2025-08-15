import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # Base configuration shared across all environments
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # Disable event notifications to save memory

class DevelopmentConfig(Config):
    # Development environment settings
    DEBUG = True  # Enable debug mode for detailed error messages
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://the_desiinger:LightroomA@db:5432/todo_local'

class ProductionConfig(Config):
    # Production environment settings
    DEBUG = False  # Disable debug mode for security
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://the_desiinger:LightroomA@db:5432/todo_local'

# Configuration mapping for easy environment switching
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}