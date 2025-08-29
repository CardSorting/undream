"""
Main application file for AI Image Generator API
Initializes Flask app and database
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from models import db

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

# Initialize the database
db.init_app(app)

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
