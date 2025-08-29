"""
Main application file for AI Image Generator API
Initializes Flask app and database
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from flask_login import LoginManager
from flask_session import Session
from models import db, User

class Base(DeclarativeBase):
    pass

# Create the Flask app
app = Flask(__name__)

# Setup secret key
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "ai-image-generator-api-secret"

# Configure the database
database_url = os.environ.get("DATABASE_URL")
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Configure Flask-Session
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_USE_SIGNER'] = True
app.config['SESSION_KEY_PREFIX'] = 'ai_image_'

# Initialize the database
db.init_app(app)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# Initialize Flask-Session
Session(app)

@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login"""
    return User.query.get(int(user_id))

# API Keys for backward compatibility
app.config['API_KEYS'] = {
    os.getenv("API_KEY", "default-key"): "default-user"
}

# Register blueprints
from auth import auth_bp
app.register_blueprint(auth_bp)

# Create tables
with app.app_context():
    # Import models to ensure they're registered
    from models import User, Session, Image, ProductMockup, UserQuery, RateLimit
    
    # Create all tables
    db.create_all()
    print("Database tables created successfully!")

@app.route("/health")
def health_check():
    return "OK", 200

if __name__ == "__main__":
    app.run(debug=True)
