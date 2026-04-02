import os

class Config:
    # Secret key for JWT and sessions. In production, use environment variables.
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-key-for-finance-app-jwt-123'
    
    # Database Configuration (SQLite for local development)
    base_dir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(base_dir, 'finance.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT Configuration
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours in seconds
