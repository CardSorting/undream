"""
Database Service for AI Image API
Handles persistent storage for sessions, images, and user data
"""

import os
import hashlib
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, List, Tuple, Any
from sqlalchemy import and_, or_
from models import db, User, Session, Image, ProductMockup, UserQuery, RateLimit
from services.database_context_manager import with_db_context, ensure_db_context

logger = logging.getLogger(__name__)

class DatabaseService:
    """Service for managing persistent database operations"""
    
    def __init__(self):
        """Initialize database service"""
        self.session_timeout_minutes = 30
        logger.info("Database service initialized")
    
    # ==================== USER MANAGEMENT ====================
    
    @with_db_context
    def get_or_create_user(self, user_id: str, username: str) -> User:
        """
        Get existing user or create new one
        
        Args:
            user_id: User ID as string
            username: Username
            
        Returns:
            User object
        """
        try:
            user = User.query.filter_by(user_id=user_id).first()
            
            if not user:
                user = User(
                    user_id=user_id,
                    username=username,
                    created_at=datetime.now(timezone.utc),
                    last_active=datetime.now(timezone.utc)
                )
                db.session.add(user)
                db.session.commit()
                logger.info(f"Created new user: {username} ({user_id})")
            else:
                # Update last active and username if changed
                user.last_active = datetime.now(timezone.utc)
                if user.username != username:
                    user.username = username
                db.session.commit()
            
            return user
            
        except Exception as e:
            logger.error(f"Error getting/creating user {user_id}: {e}")
            db.session.rollback()
            raise
    
    @with_db_context
    def update_user_preferences(self, user_id: str, preferences: Dict) -> bool:
        """
        Update user preferences
        
        Args:
            user_id: User ID
            preferences: Dictionary of preferences to update
            
        Returns:
            True if successful
        """
        try:
            user = User.query.filter_by(user_id=user_id).first()
            if not user:
                return False
            
            if 'preferred_aspect_ratio' in preferences:
                user.preferred_aspect_ratio = preferences['preferred_aspect_ratio']
            
            db.session.commit()
            logger.debug(f"Updated preferences for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating user preferences: {e}")
            db.session.rollback()
            return False
    
    # ==================== SESSION MANAGEMENT ====================
    
    @with_db_context
    def create_session(self, user_id: str, session_id: str, original_prompt: str) -> Optional[Session]:
        """
        Create a new persistent session
        
        Args:
            user_id: User ID
            session_id: Session ID
            original_prompt: Initial prompt for the session
            
        Returns:
            Session object if successful
        """
        try:
            user = self.get_or_create_user(user_id, "Unknown")
            
            # End any existing active session for this user in this session
            self.end_session(user_id, session_id)
            
            # Create session key
            session_key = f"{user_id}_{session_id}_{int(datetime.utcnow().timestamp())}"
            
            # Create new session
            session = Session(
                session_key=session_key,
                user_id=user.id,
                session_id=session_id,
                original_prompt=original_prompt,
                created_at=datetime.utcnow(),
                last_activity=datetime.utcnow(),
                expires_at=datetime.utcnow() + timedelta(minutes=self.session_timeout_minutes),
                is_active=True,
                generation_count=0
            )
            
            db.session.add(session)
            db.session.commit()
            
            logger.info(f"Created session {session_key} for user {user_id}")
            return session
            
        except Exception as e:
            logger.error(f"Error creating session: {e}")
            db.session.rollback()
            return None
    
    @with_db_context
    def get_session(self, user_id: str, session_id: str) -> Optional[Session]:
        """
        Get active session for user in session
        
        Args:
            user_id: User ID
            session_id: Session ID
            
        Returns:
            Session object if active session exists
        """
        try:
            user = User.query.filter_by(user_id=user_id).first()
            if not user:
                return None
            
            session = Session.query.filter(
                and_(
                    Session.user_id == user.id,
                    Session.session_id == session_id,
                    Session.is_active == True,
                    Session.expires_at > datetime.now(timezone.utc)
                )
            ).first()
            
            if session:
                # Update last activity
                session.last_activity = datetime.now(timezone.utc)
                db.session.commit()
            
            return session
            
        except Exception as e:
            logger.error(f"Error getting session: {e}")
            return None
    
    @with_db_context
    def update_session(self, session_key: str, **kwargs) -> bool:
        """
        Update session data
        
        Args:
            session_key: Session key to update
            **kwargs: Fields to update
            
        Returns:
            True if successful
        """
        try:
            session = Session.query.filter_by(session_key=session_key).first()
            if not session:
                return False
            
            # Update allowed fields
            allowed_fields = ['generation_count', 'current_image_id', 'response_id', 'conversation_context']
            for field, value in kwargs.items():
                if field in allowed_fields:
                    setattr(session, field, value)
            
            session.last_activity = datetime.now(timezone.utc)
            db.session.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating session {session_key}: {e}")
            db.session.rollback()
            return False
    
    @with_db_context
    def end_session(self, user_id: str, session_id: str) -> bool:
        """
        End active session for user in session
        
        Args:
            user_id: User ID
            session_id: Session ID
            
        Returns:
            True if session was ended
        """
        try:
            user = User.query.filter_by(user_id=user_id).first()
            if not user:
                return False
            
            session = Session.query.filter(
                and_(
                    Session.user_id == user.id,
                    Session.session_id == session_id,
                    Session.is_active == True
                )
            ).first()
            
            if session:
                session.is_active = False
                session.last_activity = datetime.now(timezone.utc)
                db.session.commit()
                logger.info(f"Ended session {session.session_key}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error ending session: {e}")
            db.session.rollback()
            return False
    
    @with_db_context
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions
        
        Returns:
            Number of sessions cleaned up
        """
        try:
            current_time = datetime.now(timezone.utc)
            
            expired_sessions = Session.query.filter(
                or_(
                    Session.expires_at < current_time,
                    and_(
                        Session.is_active == True,
                        Session.last_activity < current_time - timedelta(minutes=self.session_timeout_minutes)
                    )
                )
            ).all()
            
            count = 0
            for session in expired_sessions:
                session.is_active = False
                count += 1
            
            if count > 0:
                db.session.commit()
                logger.info(f"Cleaned up {count} expired sessions")
            
            return count
            
        except Exception as e:
            logger.error(f"Error cleaning up sessions: {e}")
            db.session.rollback()
            return 0
    
    # ==================== IMAGE MANAGEMENT ====================
    
    @with_db_context
    def store_image(self, user_id: str, session_key: str, prompt: str, 
                   image_bytes: bytes, aspect_ratio: str = "16:9", 
                   metadata: Optional[Dict] = None) -> Optional[Image]:
        """
        Store generated image with metadata
        
        Args:
            user_id: User ID
            session_key: Session key
            prompt: Image generation prompt
            image_bytes: Image data
            aspect_ratio: Image aspect ratio
            metadata: Additional metadata
            
        Returns:
            Image object if successful
        """
        try:
            user = User.query.filter_by(user_id=user_id).first()
            session = Session.query.filter_by(session_key=session_key).first()
            
            if not user:
                logger.error(f"User not found: {user_id}")
                return None
            
            # Generate hash for deduplication
            image_hash = hashlib.sha256(image_bytes).hexdigest()
            
            # Check if image already exists
            existing_image = Image.query.filter_by(image_hash=image_hash).first()
            if existing_image:
                logger.info(f"Image already exists: {image_hash[:8]}")
                return existing_image
            
            # Create new image record
            image = Image(
                user_id=user.id,
                session_id=session.id if session else None,
                image_hash=image_hash,
                prompt=prompt,
                aspect_ratio=aspect_ratio,
                image_data=image_bytes,
                file_size=len(image_bytes),
                image_metadata=metadata or {},
                created_at=datetime.now(timezone.utc),
                is_processed=False
            )
            
            db.session.add(image)
            db.session.commit()
            
            # Update session with current image
            if session:
                session.current_image_id = image.id
                session.generation_count += 1
                db.session.commit()
            
            logger.info(f"Stored image {image.id} for user {user_id}")
            return image
            
        except Exception as e:
            logger.error(f"Error storing image: {e}")
            db.session.rollback()
            return None
    
    @with_db_context
    def get_image(self, image_id: int) -> Optional[Image]:
        """
        Get image by ID
        
        Args:
            image_id: Image ID
            
        Returns:
            Image object if found
        """
        try:
            return Image.query.get(image_id)
        except Exception as e:
            logger.error(f"Error getting image {image_id}: {e}")
            return None
    
    @with_db_context
    def get_user_images(self, user_id: str, limit: int = 10) -> List[Image]:
        """
        Get recent images for user
        
        Args:
            user_id: User ID
            limit: Maximum number of images to return
            
        Returns:
            List of Image objects
        """
        try:
            user = User.query.filter_by(user_id=user_id).first()
            if not user:
                return []
            
            images = Image.query.filter_by(user_id=user.id)\
                               .order_by(Image.created_at.desc())\
                               .limit(limit)\
                               .all()
            
            return images
            
        except Exception as e:
            logger.error(f"Error getting user images: {e}")
            return []
    
    @with_db_context
    def get_session_images(self, session_key: str) -> List[Image]:
        """
        Get all images for a session
        
        Args:
            session_key: Session key
            
        Returns:
            List of Image objects
        """
        try:
            session = Session.query.filter_by(session_key=session_key).first()
            if not session:
                return []
            
            images = Image.query.filter_by(session_id=session.id)\
                               .order_by(Image.created_at.desc())\
                               .all()
            
            return images
            
        except Exception as e:
            logger.error(f"Error getting session images: {e}")
            return []
    
    # ==================== PRODUCT MOCKUP MANAGEMENT ====================
    
    @with_db_context
    def store_product_mockup(self, original_image_id: int, discord_id: str, 
                           product_type: str, mockup_prompt: str, 
                           mockup_image_bytes: bytes) -> Optional[ProductMockup]:
        """
        Store product mockup
        
        Args:
            original_image_id: ID of original image
            discord_id: Discord user ID
            product_type: Type of product (shirt, hoodie, etc.)
            mockup_prompt: Mockup generation prompt
            mockup_image_bytes: Mockup image data
            
        Returns:
            ProductMockup object if successful
        """
        try:
            user = User.query.filter_by(discord_id=discord_id).first()
            if not user:
                return None
            
            # Generate hash for mockup image
            mockup_hash = hashlib.sha256(mockup_image_bytes).hexdigest()
            
            mockup = ProductMockup(
                original_image_id=original_image_id,
                user_id=user.id,
                product_type=product_type,
                mockup_prompt=mockup_prompt,
                mockup_image_hash=mockup_hash,
                mockup_image_data=mockup_image_bytes,
                file_size=len(mockup_image_bytes),
                created_at=datetime.now(timezone.utc),
                generation_status='completed'
            )
            
            db.session.add(mockup)
            db.session.commit()
            
            logger.info(f"Stored product mockup {mockup.id} for {product_type}")
            return mockup
            
        except Exception as e:
            logger.error(f"Error storing product mockup: {e}")
            db.session.rollback()
            return None
    
    # ==================== QUERY TRACKING ====================
    
    @with_db_context
    def log_user_query(self, user_id: str, session_id: str, query_type: str, 
                      query_text: str, response_status: str = 'success', 
                      response_time_ms: Optional[int] = None, 
                      error_message: Optional[str] = None) -> bool:
        """
        Log user query for analytics
        
        Args:
            user_id: User ID
            session_id: Session ID
            query_type: Type of query (image, edit, mockup, help)
            query_text: Query text
            response_status: Response status
            response_time_ms: Response time in milliseconds
            error_message: Error message if failed
            
        Returns:
            True if logged successfully
        """
        try:
            user = self.get_or_create_user(discord_id, "Unknown")
            session = self.get_session(discord_id, channel_id)
            
            query = UserQuery(
                user_id=user.id,
                session_id=session.id if session else None,
                query_type=query_type,
                query_text=query_text,
                channel_id=channel_id,
                response_status=response_status,
                response_time_ms=response_time_ms,
                error_message=error_message,
                created_at=datetime.now(timezone.utc)
            )
            
            db.session.add(query)
            db.session.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"Error logging user query: {e}")
            db.session.rollback()
            return False
    
    # ==================== RATE LIMITING ====================
    
    @with_db_context
    def check_rate_limit(self, discord_id: str) -> Tuple[bool, int]:
        """
        Check if user is within rate limits
        
        Args:
            discord_id: Discord user ID
            
        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        try:
            user = User.query.filter_by(discord_id=discord_id).first()
            if not user:
                return True, 3  # New users get full quota
            
            rate_limit = RateLimit.query.filter_by(user_id=user.id).first()
            if not rate_limit:
                # Create new rate limit record
                rate_limit = RateLimit(
                    user_id=user.id,
                    request_count=0,
                    window_start=datetime.now(timezone.utc),
                    window_duration_minutes=10,
                    max_requests=3
                )
                db.session.add(rate_limit)
                db.session.commit()
            
            current_time = datetime.now(timezone.utc)
            window_elapsed = (current_time - rate_limit.window_start).total_seconds() / 60
            
            # Reset window if expired
            if window_elapsed >= rate_limit.window_duration_minutes:
                rate_limit.request_count = 0
                rate_limit.window_start = current_time
                db.session.commit()
            
            remaining = rate_limit.max_requests - rate_limit.request_count
            is_allowed = remaining > 0
            
            return is_allowed, remaining
            
        except Exception as e:
            logger.error(f"Error checking rate limit: {e}")
            return True, 3  # Default to allowing on error
    
    @with_db_context
    def increment_rate_limit(self, discord_id: str) -> bool:
        """
        Increment rate limit counter for user
        
        Args:
            discord_id: Discord user ID
            
        Returns:
            True if incremented successfully
        """
        try:
            user = User.query.filter_by(discord_id=discord_id).first()
            if not user:
                return False
            
            rate_limit = RateLimit.query.filter_by(user_id=user.id).first()
            if rate_limit:
                rate_limit.request_count += 1
                rate_limit.last_request = datetime.now(timezone.utc)
                db.session.commit()
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error incrementing rate limit: {e}")
            db.session.rollback()
            return False
    
    # ==================== ANALYTICS ====================
    
    @with_db_context
    def get_user_stats(self, discord_id: str) -> Dict[str, Any]:
        """
        Get user statistics
        
        Args:
            discord_id: Discord user ID
            
        Returns:
            Dictionary with user statistics
        """
        try:
            user = User.query.filter_by(discord_id=discord_id).first()
            if not user:
                return {}
            
            # Get counts
            total_images = Image.query.filter_by(user_id=user.id).count()
            total_sessions = Session.query.filter_by(user_id=user.id).count()
            total_mockups = ProductMockup.query.filter_by(user_id=user.id).count()
            total_queries = UserQuery.query.filter_by(user_id=user.id).count()
            
            # Get recent activity
            recent_images = Image.query.filter_by(user_id=user.id)\
                                     .filter(Image.created_at > datetime.now(timezone.utc) - timedelta(days=7))\
                                     .count()
            
            return {
                'total_images': total_images,
                'total_sessions': total_sessions,
                'total_mockups': total_mockups,
                'total_queries': total_queries,
                'recent_images_7d': recent_images,
                'member_since': user.created_at.isoformat(),
                'last_active': user.last_active.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            return {}