import logging
from typing import Optional, Dict, Tuple
from utils.conversation_manager import ConversationManager

logger = logging.getLogger(__name__)

class SessionManagementService:
    """
    Service focused on managing user sessions and conversation state
    Handles session lifecycle, tracking, and cleanup
    """
    
    def __init__(self):
        """Initialize session management service"""
        self.conversation_manager = ConversationManager()
    
    def get_session_info(self, user_id: int, channel_id: int) -> Optional[Dict]:
        """
        Get information about user's active session
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            
        Returns:
            Session information dictionary or None if no active session
        """
        session = self.conversation_manager.get_session(user_id, channel_id)
        
        if not session:
            return None
        
        return {
            'generation_count': session.generation_count,
            'created_at': session.created_at,
            'last_activity': session.last_activity,
            'is_active': True,
            'session_id': f"{user_id}_{channel_id}"
        }
    
    def start_new_session(self, user_id: int, channel_id: int, initial_data: Dict) -> bool:
        """
        Start a new session for the user
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            initial_data: Initial session data
            
        Returns:
            True if session started successfully
        """
        try:
            # End any existing session first
            self.end_session(user_id, channel_id)
            
            # Create new session with initial data
            session_key = self.conversation_manager.create_session(
                user_id, 
                channel_id, 
                initial_data.get('response_id', ''),
                initial_data.get('image_data', '')
            )
            
            logger.info(f"Started new session for user {user_id} in channel {channel_id}")
            return session_key is not None
            
        except Exception as e:
            logger.error(f"Error starting new session: {e}")
            return False
    
    def update_session(self, user_id: int, channel_id: int, response_id: str, image_data: str) -> bool:
        """
        Update existing session with new data
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            response_id: New response ID
            image_data: New image data
            
        Returns:
            True if session updated successfully
        """
        try:
            self.conversation_manager.update_session(user_id, channel_id, response_id, image_data)
            logger.debug(f"Updated session for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating session: {e}")
            return False
    
    def end_session(self, user_id: int, channel_id: int) -> Tuple[bool, Optional[Dict]]:
        """
        End user's editing session
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            
        Returns:
            Tuple of (success, session_info_before_ending)
        """
        session = self.conversation_manager.get_session(user_id, channel_id)
        
        if not session:
            return False, None
        
        session_info = {
            'generation_count': session.generation_count,
            'duration_minutes': (session.last_activity - session.created_at) / 60,
            'session_id': f"{user_id}_{channel_id}"
        }
        
        success = self.conversation_manager.end_user_session(user_id, channel_id)
        
        if success:
            logger.info(f"Ended session for user {user_id} after {session_info['generation_count']} generations")
        
        return success, session_info
    
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions
        
        Returns:
            Number of sessions cleaned up
        """
        try:
            # This would need to be implemented in ConversationManager
            # For now, return 0 as placeholder
            return 0
            
        except Exception as e:
            logger.error(f"Error cleaning up sessions: {e}")
            return 0
    
    def get_session_stats(self) -> Dict:
        """
        Get overall session statistics
        
        Returns:
            Dictionary with session statistics
        """
        return self.conversation_manager.get_stats()
    
    def has_active_session(self, user_id: int, channel_id: int) -> bool:
        """
        Check if user has an active session
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            
        Returns:
            True if user has active session
        """
        session = self.conversation_manager.get_session(user_id, channel_id)
        return session is not None
    
    def create_session(self, user_id: int, channel_id: int, prompt: str) -> str:
        """
        Create a new session (compatibility method for orchestration service)
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            prompt: Initial prompt for the session
            
        Returns:
            Session key/ID
        """
        # Use the conversation manager's create_session method directly
        return self.conversation_manager.create_session(
            user_id, 
            channel_id, 
            response_id="", 
            image_data=""
        )