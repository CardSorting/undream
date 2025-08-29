"""
Migration script to transition from custom session management to Flask-Login authentication
"""

import os
import sys
import logging
from datetime import datetime, timezone
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
import secrets
import string

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Create Flask app for migration"""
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
    
    return app

def generate_user_id():
    """Generate a unique user ID"""
    return f"user_{secrets.token_urlsafe(16)}"

def generate_referral_code():
    """Generate a unique referral code"""
    return ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))

def migrate_users():
    """Migrate existing users to new authentication system"""
    app = create_app()
    
    with app.app_context():
        from models import db, User
        
        # Check if we need to add new columns
        inspector = db.inspect(db.engine)
        existing_columns = [col['name'] for col in inspector.get_columns('users')]
        
        logger.info("Checking for required columns...")
        
        # Add missing columns if they don't exist
        if 'email' not in existing_columns:
            logger.info("Adding email column...")
            db.engine.execute('ALTER TABLE users ADD COLUMN email VARCHAR(120)')
            db.engine.execute('CREATE INDEX ix_users_email ON users (email)')
        
        if 'password_hash' not in existing_columns:
            logger.info("Adding password_hash column...")
            db.engine.execute('ALTER TABLE users ADD COLUMN password_hash VARCHAR(255)')
        
        if 'is_active' not in existing_columns:
            logger.info("Adding is_active column...")
            db.engine.execute('ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT TRUE')
        
        if 'is_verified' not in existing_columns:
            logger.info("Adding is_verified column...")
            db.engine.execute('ALTER TABLE users ADD COLUMN is_verified BOOLEAN DEFAULT FALSE')
        
        if 'last_login' not in existing_columns:
            logger.info("Adding last_login column...")
            db.engine.execute('ALTER TABLE users ADD COLUMN last_login TIMESTAMP')
        
        if 'referral_code' not in existing_columns:
            logger.info("Adding referral_code column...")
            db.engine.execute('ALTER TABLE users ADD COLUMN referral_code VARCHAR(10)')
            db.engine.execute('CREATE UNIQUE INDEX ix_users_referral_code ON users (referral_code)')
        
        # Get all existing users
        users = User.query.all()
        logger.info(f"Found {len(users)} existing users")
        
        migrated_count = 0
        for user in users:
            try:
                # Set default values for new required fields
                if not hasattr(user, 'email') or not user.email:
                    user.email = f"{user.user_id}@migrated.local"
                
                if not hasattr(user, 'password_hash') or not user.password_hash:
                    # Generate a random password hash for migrated users
                    # They'll need to reset their password
                    user.password_hash = generate_password_hash(secrets.token_urlsafe(32))
                
                if not hasattr(user, 'is_active'):
                    user.is_active = True
                
                if not hasattr(user, 'is_verified'):
                    user.is_verified = False
                
                if not hasattr(user, 'referral_code') or not user.referral_code:
                    user.referral_code = generate_referral_code()
                
                migrated_count += 1
                
            except Exception as e:
                logger.error(f"Error migrating user {user.user_id}: {e}")
                continue
        
        # Commit all changes
        db.session.commit()
        logger.info(f"Successfully migrated {migrated_count} users")
        
        return migrated_count

def create_default_admin():
    """Create a default admin user"""
    app = create_app()
    
    with app.app_context():
        from models import db, User
        
        # Check if admin user already exists
        admin_email = "admin@example.com"
        existing_admin = User.query.filter_by(email=admin_email).first()
        
        if existing_admin:
            logger.info("Admin user already exists")
            return existing_admin
        
        # Create admin user
        admin_user = User(
            user_id="admin",
            username="admin",
            email=admin_email,
            is_active=True,
            is_verified=True,
            referral_code=generate_referral_code()
        )
        admin_user.set_password("admin123")  # Change this in production!
        
        db.session.add(admin_user)
        db.session.commit()
        
        logger.info("Created default admin user: admin@example.com / admin123")
        logger.warning("IMPORTANT: Change the admin password in production!")
        
        return admin_user

def cleanup_old_session_data():
    """Clean up old session data from memory"""
    logger.info("Cleaning up old session data...")
    
    # The old ConversationManager stored sessions in memory
    # This will be cleaned up when the application restarts
    logger.info("Old session data will be cleared on application restart")

def main():
    """Main migration function"""
    logger.info("Starting authentication system migration...")
    
    try:
        # Migrate existing users
        migrated_count = migrate_users()
        
        # Create default admin user
        create_default_admin()
        
        # Cleanup old session data
        cleanup_old_session_data()
        
        logger.info("Migration completed successfully!")
        logger.info(f"Migrated {migrated_count} users to new authentication system")
        logger.info("New authentication endpoints available:")
        logger.info("  POST /auth/register - Register new user")
        logger.info("  POST /auth/login - Login user")
        logger.info("  POST /auth/logout - Logout user")
        logger.info("  GET /auth/profile - Get user profile")
        logger.info("  PUT /auth/profile - Update user profile")
        logger.info("  POST /auth/change-password - Change password")
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
