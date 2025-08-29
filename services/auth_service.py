"""
Authentication service using Flask-Login and proper session management
Replaces the custom session management system
"""

import logging
import secrets
import string
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
from flask import current_app, session
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Session
import uuid

logger = logging.getLogger(__name__)

class AuthService:
    """Service for handling user authentication and session management"""
    
    def __init__(self):
        """Initialize authentication service"""
        self.session_timeout = 1800  # 30 minutes default
    
    def register_user(self, username: str, email: str, password: str, user_id: str = None) -> Dict[str, Any]:
        """
        Register a new user
        
        Args:
            username: Username for the account
            email: Email address
            password: Plain text password
            user_id: Optional custom user ID
            
        Returns:
            Dictionary with registration result
        """
        try:
            # Check if user already exists
            if User.query.filter_by(email=email).first():
                return {
                    'success': False,
                    'error': 'Email already registered'
                }
            
            if User.query.filter_by(username=username).first():
                return {
                    'success': False,
                    'error': 'Username already taken'
                }
            
            # Generate user_id if not provided
            if not user_id:
                user_id = self._generate_user_id()
            
            # Create new user
            user = User(
                user_id=user_id,
                username=username,
                email=email
            )
            user.set_password(password)
            
            # Generate referral code
            user.referral_code = self._generate_referral_code()
            
            # Save to database
            db.session.add(user)
            db.session.commit()
            
            logger.info(f"Registered new user: {username} ({email})")
            
            return {
                'success': True,
                'user_id': user.user_id,
                'username': user.username,
                'email': user.email
            }
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error registering user: {e}")
            return {
                'success': False,
                'error': 'Registration failed'
            }
    
    def authenticate_user(self, email: str, password: str) -> Dict[str, Any]:
        """
        Authenticate a user with email and password
        
        Args:
            email: User's email
            password: Plain text password
            
        Returns:
            Dictionary with authentication result
        """
        try:
            user = User.query.filter_by(email=email).first()
            
            if not user or not user.check_password(password):
                return {
                    'success': False,
                    'error': 'Invalid email or password'
                }
            
            if not user.is_active:
                return {
                    'success': False,
                    'error': 'Account is deactivated'
                }
            
            # Update last login and activity
            user.last_login = datetime.now(timezone.utc)
            user.last_active = datetime.now(timezone.utc)
            db.session.commit()
            
            # Login user with Flask-Login
            login_user(user, remember=True)
            
            logger.info(f"User authenticated: {user.username} ({user.email})")
            
            return {
                'success': True,
                'user_id': user.user_id,
                'username': user.username,
                'email': user.email
            }
            
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return {
                'success': False,
                'error': 'Authentication failed'
            }
    
    def authenticate_with_api_key(self, api_key: str) -> Dict[str, Any]:
        """
        Authenticate a user with API key (for backward compatibility)
        
        Args:
            api_key: API key from request headers
            
        Returns:
            Dictionary with authentication result
        """
        try:
            # For now, we'll use a simple API key system
            # In production, you might want to store API keys in the database
            api_keys = current_app.config.get('API_KEYS', {})
            
            if api_key not in api_keys:
                return {
                    'success': False,
                    'error': 'Invalid API key'
                }
            
            # Get user info from API key
            user_info = api_keys[api_key]
            
            # Find or create user based on API key
            user = User.query.filter_by(user_id=user_info).first()
            
            if not user:
                # Create a temporary user for API key authentication
                user = User(
                    user_id=user_info,
                    username=f"api_user_{user_info}",
                    email=f"{user_info}@api.local",
                    password_hash=generate_password_hash(secrets.token_urlsafe(32))
                )
                db.session.add(user)
                db.session.commit()
            
            # Update last activity
            user.last_active = datetime.now(timezone.utc)
            db.session.commit()
            
            # Login user with Flask-Login
            login_user(user, remember=True)
            
            return {
                'success': True,
                'user_id': user.user_id,
                'username': user.username,
                'email': user.email
            }
            
        except Exception as e:
            logger.error(f"Error authenticating with API key: {e}")
            return {
                'success': False,
                'error': 'API key authentication failed'
            }
    
    def logout_user(self) -> bool:
        """
        Logout the current user
        
        Returns:
            True if logout successful
        """
        try:
            if current_user.is_authenticated:
                logout_user()
                logger.info(f"User logged out: {current_user.username}")
            return True
        except Exception as e:
            logger.error(f"Error during logout: {e}")
            return False
    
    def get_current_user(self) -> Optional[User]:
        """
        Get the currently authenticated user
        
        Returns:
            User object if authenticated, None otherwise
        """
        if current_user.is_authenticated:
            return current_user
        return None
    
    def create_session(self, user_id: int, session_id: str = None, prompt: str = "") -> str:
        """
        Create a new session for the user (compatibility with existing code)
        
        Args:
            user_id: User ID
            session_id: Session ID (if None, will generate one)
            prompt: Initial prompt for the session
            
        Returns:
            Session ID
        """
        try:
            # Generate session ID if not provided
            if not session_id:
                session_id = str(uuid.uuid4())
            
            # Create session key
            session_key = f"{user_id}_{session_id}"
            
            # Check if session already exists
            existing_session = Session.query.filter_by(session_key=session_key).first()
            if existing_session:
                # Update existing session
                existing_session.last_activity = datetime.utcnow()
                existing_session.original_prompt = prompt
                db.session.commit()
                return session_id
            
            # Create new session
            expires_at = datetime.utcnow() + timedelta(seconds=self.session_timeout)
            
            new_session = Session(
                session_key=session_key,
                user_id=user_id,
                session_id=session_id,
                original_prompt=prompt,
                expires_at=expires_at
            )
            
            db.session.add(new_session)
            db.session.commit()
            
            logger.info(f"Created new session {session_id} for user {user_id}")
            return session_id
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creating session: {e}")
            return None
    
    def get_session(self, user_id: int, session_id: str) -> Optional[Session]:
        """
        Get session for user
        
        Args:
            user_id: User ID
            session_id: Session ID
            
        Returns:
            Session object if found and active, None otherwise
        """
        try:
            session_key = f"{user_id}_{session_id}"
            session_obj = Session.query.filter_by(session_key=session_key).first()
            
            if session_obj and session_obj.is_active and not session_obj.is_expired:
                # Update last activity
                session_obj.last_activity = datetime.utcnow()
                db.session.commit()
                return session_obj
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting session: {e}")
            return None
    
    def update_session(self, user_id: int, session_id: str, response_id: str, image_data: str) -> bool:
        """
        Update session with new data
        
        Args:
            user_id: User ID
            session_id: Session ID
            response_id: New response ID
            image_data: New image data
            
        Returns:
            True if session updated successfully
        """
        try:
            session_obj = self.get_session(user_id, session_id)
            if not session_obj:
                return False
            
            session_obj.response_id = response_id
            session_obj.generation_count += 1
            session_obj.last_activity = datetime.utcnow()
            
            db.session.commit()
            return True
            
        except Exception as e:
            logger.error(f"Error updating session: {e}")
            return False
    
    def end_session(self, user_id: int, session_id: str) -> bool:
        """
        End user's session
        
        Args:
            user_id: User ID
            session_id: Session ID
            
        Returns:
            True if session ended successfully
        """
        try:
            session_obj = self.get_session(user_id, session_id)
            if not session_obj:
                return False
            
            session_obj.is_active = False
            db.session.commit()
            
            logger.info(f"Ended session {session_id} for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error ending session: {e}")
            return False
    
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions
        
        Returns:
            Number of sessions cleaned up
        """
        try:
            expired_sessions = Session.query.filter(
                Session.expires_at < datetime.utcnow()
            ).all()
            
            count = len(expired_sessions)
            for session_obj in expired_sessions:
                session_obj.is_active = False
            
            db.session.commit()
            
            if count > 0:
                logger.info(f"Cleaned up {count} expired sessions")
            
            return count
            
        except Exception as e:
            logger.error(f"Error cleaning up sessions: {e}")
            return 0
    
    def _generate_user_id(self) -> str:
        """Generate a unique user ID"""
        return f"user_{secrets.token_urlsafe(16)}"
    
    def _generate_referral_code(self) -> str:
        """Generate a unique referral code"""
        while True:
            code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
            if not User.query.filter_by(referral_code=code).first():
                return code
