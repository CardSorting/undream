"""
Persistent Session Management Service
Database-backed session management with user-based queries for button interactions
"""

import logging
import asyncio
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, List, Tuple, Any
from services.database_service import DatabaseService
from models import db, User, Session, Image, ProductMockup

logger = logging.getLogger(__name__)

class PersistentSessionService:
    """
    Database-backed session management service
    Enables persistent sessions and user-based image/prompt queries for button interactions
    """
    
    def __init__(self):
        """Initialize persistent session service"""
        self.db_service = DatabaseService()
        logger.info("Persistent session service initialized with database backend")
    
    # ==================== SESSION MANAGEMENT ====================
    
    async def create_session(self, user_id: int, username: str, session_id: str, 
                           original_prompt: str) -> Optional[str]:
        """
        Create a new persistent session
        
        Args:
            user_id: User ID
            username: Username
            session_id: Session ID
            original_prompt: Initial prompt for the session
            
        Returns:
            Session key if successful
        """
        try:
            # Use database service without nested transactions
            session = self.db_service.create_session(
                str(user_id), 
                str(session_id), 
                original_prompt
            )
            
            if session:
                # Update username
                self.db_service.get_or_create_user(str(user_id), username)
                
                logger.info(f"Created persistent session {session.session_key} for user {username}")
                return session.session_key
            
            return None
                
        except Exception as e:
            logger.error(f"Error creating persistent session: {e}")
            return None
    
    async def get_active_session(self, user_id: int, session_id: str) -> Optional[Dict]:
        """
        Get active session for user in session
        
        Args:
            user_id: User ID
            session_id: Session ID
            
        Returns:
            Session information dictionary or None
        """
        try:
            session = self.db_service.get_session(str(user_id), str(session_id))
            
            if not session:
                return None
            
            # Get current image if exists
            current_image = None
            if session.current_image_id:
                current_image = self.db_service.get_image(session.current_image_id)
            
            return {
                'session_key': session.session_key,
                'original_prompt': session.original_prompt,
                'generation_count': session.generation_count,
                'created_at': session.created_at.isoformat(),
                'last_activity': session.last_activity.isoformat(),
                'current_image_id': session.current_image_id,
                'current_image_hash': current_image.image_hash if current_image else None,
                'is_active': session.is_active and not session.is_expired
            }
                
        except Exception as e:
            logger.error(f"Error getting active session: {e}")
            return None
    
    async def update_session_activity(self, session_key: str, **kwargs) -> bool:
        """
        Update session with new activity
        
        Args:
            session_key: Session key to update
            **kwargs: Additional data to update
            
        Returns:
            True if successful
        """
        try:
            return self.db_service.update_session(session_key, **kwargs)
                
        except Exception as e:
            logger.error(f"Error updating session activity: {e}")
            return False
    
    # ==================== IMAGE STORAGE AND RETRIEVAL ====================
    
    async def store_generated_image(self, user_id: int, username: str, session_key: str, 
                                  prompt: str, image_bytes: bytes, aspect_ratio: str = "16:9",
                                  metadata: Optional[Dict] = None) -> Optional[int]:
        """
        Store generated image with session association
        
        Args:
            user_id: User ID
            username: Username
            session_key: Session key
            prompt: Image generation prompt
            image_bytes: Generated image data
            aspect_ratio: Image aspect ratio
            metadata: Additional metadata
            
        Returns:
            Image ID if successful
        """
        try:
            # Ensure user exists
            self.db_service.get_or_create_user(str(user_id), username)
            
            # Store image
            image = self.db_service.store_image(
                str(user_id), 
                session_key, 
                prompt, 
                image_bytes, 
                aspect_ratio, 
                metadata
            )
            
            if image:
                logger.info(f"Stored image {image.id} for session {session_key}")
                return image.id
            
            return None
                
        except Exception as e:
            logger.error(f"Error storing generated image: {e}")
            return None
    
    async def get_session_images(self, session_key: str) -> List[Dict]:
        """
        Get all images for a session
        
        Args:
            session_key: Session key
            
        Returns:
            List of image information dictionaries
        """
        try:
                images = self.db_service.get_session_images(session_key)
                
                return [{
                    'id': img.id,
                    'prompt': img.prompt,
                    'aspect_ratio': img.aspect_ratio,
                    'image_hash': img.image_hash,
                    'created_at': img.created_at.isoformat(),
                    'file_size': img.file_size,
                    'metadata': img.image_metadata or {}
                } for img in images]
                
        except Exception as e:
            logger.error(f"Error getting session images: {e}")
            return []
    
    async def get_user_recent_images(self, user_id: int, limit: int = 10) -> List[Dict]:
        """
        Get user's recent images across all sessions
        
        Args:
            user_id: Discord user ID
            limit: Maximum number of images to return
            
        Returns:
            List of image information dictionaries
        """
        try:
                images = self.db_service.get_user_images(str(user_id), limit)
                
                return [{
                    'id': img.id,
                    'prompt': img.prompt,
                    'aspect_ratio': img.aspect_ratio,
                    'image_hash': img.image_hash,
                    'created_at': img.created_at.isoformat(),
                    'file_size': img.file_size,
                    'metadata': img.image_metadata or {}
                } for img in images]
                
        except Exception as e:
            logger.error(f"Error getting user recent images: {e}")
            return []
    
    # ==================== BUTTON INTERACTION SUPPORT ====================
    
    async def get_current_image_for_mockup(self, user_id: int, channel_id: int) -> Optional[Tuple[int, bytes, str]]:
        """
        Get current image data for button mockup generation
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            
        Returns:
            Tuple of (image_id, image_bytes, original_prompt) or None
        """
        try:
            session = self.db_service.get_session(str(user_id), str(channel_id))
            
            if not session:
                logger.warning(f"No session found for user {user_id} in channel {channel_id}")
                return None
            
            # If session has current image, use that
            if hasattr(session, 'current_image_id') and session.current_image_id:
                image = self.db_service.get_image(session.current_image_id)
                if image and hasattr(image, 'image_data') and image.image_data:
                    return (image.id, image.image_data, session.original_prompt)
            
            # Otherwise, get most recent image for this user
            recent_images = self.db_service.get_user_images(str(user_id), limit=1)
            if recent_images:
                image = recent_images[0]
                return (image.id, image.image_data, image.prompt)
            
            logger.warning(f"No images found for user {user_id}")
            return None
                
        except Exception as e:
            logger.error(f"Error getting current image for mockup: {e}")
            return None
    
    async def store_product_mockup(self, original_image_id: int, user_id: int, 
                                 product_type: str, mockup_prompt: str,
                                 mockup_image_bytes: bytes) -> Optional[int]:
        """
        Store product mockup with database persistence
        
        Args:
            original_image_id: ID of original image
            user_id: Discord user ID
            product_type: Type of product (shirt, hoodie, etc.)
            mockup_prompt: Mockup generation prompt
            mockup_image_bytes: Generated mockup image data
            
        Returns:
            Mockup ID if successful
        """
        try:
                mockup = self.db_service.store_product_mockup(
                    original_image_id,
                    str(user_id),
                    product_type,
                    mockup_prompt,
                    mockup_image_bytes
                )
                
                if mockup:
                    logger.info(f"Stored product mockup {mockup.id} for {product_type}")
                    return mockup.id
                
                return None
                
        except Exception as e:
            logger.error(f"Error storing product mockup: {e}")
            return None
    
    # ==================== USER QUERY TRACKING ====================
    
    async def log_user_interaction(self, user_id: int, channel_id: int, 
                                 interaction_type: str, query_text: str,
                                 response_status: str = 'success',
                                 response_time_ms: Optional[int] = None,
                                 error_message: Optional[str] = None) -> bool:
        """
        Log user interaction for analytics and debugging
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            interaction_type: Type of interaction (image, edit, mockup, button_click)
            query_text: Interaction details
            response_status: Response status
            response_time_ms: Response time in milliseconds
            error_message: Error message if failed
            
        Returns:
            True if logged successfully
        """
        try:
                return self.db_service.log_user_query(
                    str(user_id),
                    str(channel_id),
                    interaction_type,
                    query_text,
                    response_status,
                    response_time_ms,
                    error_message
                )
                
        except Exception as e:
            logger.error(f"Error logging user interaction: {e}")
            return False
    
    # ==================== RATE LIMITING ====================
    
    async def check_user_rate_limit(self, user_id: int) -> Tuple[bool, int]:
        """
        Check if user is within rate limits
        
        Args:
            user_id: Discord user ID
            
        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        try:
                return self.db_service.check_rate_limit(str(user_id))
                
        except Exception as e:
            logger.error(f"Error checking rate limit: {e}")
            return True, 3  # Default to allowing on error
    
    async def increment_user_rate_limit(self, user_id: int) -> bool:
        """
        Increment rate limit counter for user
        
        Args:
            user_id: Discord user ID
            
        Returns:
            True if incremented successfully
        """
        try:
                return self.db_service.increment_rate_limit(str(user_id))
                
        except Exception as e:
            logger.error(f"Error incrementing rate limit: {e}")
            return False
    
    # ==================== CLEANUP AND MAINTENANCE ====================
    
    async def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions
        
        Returns:
            Number of sessions cleaned up
        """
        try:
                return self.db_service.cleanup_expired_sessions()
                
        except Exception as e:
            logger.error(f"Error cleaning up expired sessions: {e}")
            return 0
    
    # ==================== USER STATISTICS ====================
    
    async def get_user_statistics(self, user_id: int) -> Dict[str, Any]:
        """
        Get comprehensive user statistics
        
        Args:
            user_id: Discord user ID
            
        Returns:
            Dictionary with user statistics
        """
        try:
                return self.db_service.get_user_stats(str(user_id))
                
        except Exception as e:
            logger.error(f"Error getting user statistics: {e}")
            return {}
    
    # ==================== COMPATIBILITY METHODS ====================
    
    def create_session_sync(self, user_id: int, channel_id: int, prompt: str) -> str:
        """
        Synchronous session creation for compatibility with existing code
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            prompt: Initial prompt
            
        Returns:
            Session key
        """
        try:
            # Create a simple session key for immediate use
            session_key = f"{user_id}_{channel_id}_{int(datetime.now(timezone.utc).timestamp())}"
            
            # Schedule async database storage
            asyncio.create_task(self.create_session(user_id, "Unknown", channel_id, prompt))
            
            return session_key
            
        except Exception as e:
            logger.error(f"Error in sync session creation: {e}")
            return f"{user_id}_{channel_id}_{int(datetime.now(timezone.utc).timestamp())}"
    
    def get_session_sync(self, user_id: int, channel_id: int) -> Optional[Dict]:
        """
        Synchronous session retrieval for compatibility
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            
        Returns:
            Session information or None
        """
        try:
            # Try to get from database
            session = self.db_service.get_session(str(user_id), str(channel_id))
            
            if session:
                return {
                    'session_key': session.session_key,
                    'original_prompt': session.original_prompt,
                    'generation_count': session.generation_count,
                    'is_active': session.is_active and not session.is_expired
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error in sync session retrieval: {e}")
            return None