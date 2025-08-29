import logging
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from collections import defaultdict

logger = logging.getLogger(__name__)

@dataclass
class ImageSession:
    """Represents an active image editing session"""
    user_id: int
    channel_id: int
    response_id: str
    image_data: str  # base64 encoded image
    created_at: float
    last_activity: float
    generation_count: int = 1

class ConversationManager:
    """Manages multi-turn image editing conversations"""
    
    def __init__(self, session_timeout: int = 1800):  # 30 minutes default
        """
        Initialize conversation manager
        
        Args:
            session_timeout: Session timeout in seconds
        """
        self.session_timeout = session_timeout
        self.active_sessions: Dict[str, ImageSession] = {}
        self.user_sessions: Dict[int, List[str]] = defaultdict(list)
        
    def _get_session_key(self, user_id: int, channel_id: int) -> str:
        """Generate session key from user and channel ID"""
        return f"{user_id}_{channel_id}"
    
    def _cleanup_expired_sessions(self) -> None:
        """Remove expired sessions"""
        current_time = time.time()
        expired_keys = []
        
        for key, session in self.active_sessions.items():
            if current_time - session.last_activity > self.session_timeout:
                expired_keys.append(key)
        
        for key in expired_keys:
            session = self.active_sessions[key]
            self.user_sessions[session.user_id].remove(key)
            if not self.user_sessions[session.user_id]:
                del self.user_sessions[session.user_id]
            del self.active_sessions[key]
            logger.info(f"Expired session {key}")
    
    def create_session(self, user_id: int, channel_id: int, response_id: str, image_data: str) -> str:
        """
        Create a new image editing session
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            response_id: OpenAI response ID
            image_data: Base64 encoded image data
            
        Returns:
            Session key
        """
        self._cleanup_expired_sessions()
        
        session_key = self._get_session_key(user_id, channel_id)
        current_time = time.time()
        
        # End any existing session in this channel
        if session_key in self.active_sessions:
            self.end_session(session_key)
        
        session = ImageSession(
            user_id=user_id,
            channel_id=channel_id,
            response_id=response_id,
            image_data=image_data,
            created_at=current_time,
            last_activity=current_time
        )
        
        self.active_sessions[session_key] = session
        self.user_sessions[user_id].append(session_key)
        
        logger.info(f"Created new session {session_key} for user {user_id}")
        return session_key
    
    def get_session(self, user_id: int, channel_id: int) -> Optional[ImageSession]:
        """
        Get active session for user in channel
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            
        Returns:
            ImageSession if active, None otherwise
        """
        self._cleanup_expired_sessions()
        
        session_key = self._get_session_key(user_id, channel_id)
        return self.active_sessions.get(session_key)
    
    def update_session(self, user_id: int, channel_id: int, response_id: str, image_data: str) -> bool:
        """
        Update existing session with new image data
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            response_id: New OpenAI response ID
            image_data: New base64 encoded image data
            
        Returns:
            True if session was updated, False if no active session
        """
        session = self.get_session(user_id, channel_id)
        if not session:
            return False
        
        session.response_id = response_id
        session.image_data = image_data
        session.last_activity = time.time()
        session.generation_count += 1
        
        logger.info(f"Updated session for user {user_id}, generation count: {session.generation_count}")
        return True
    
    def end_session(self, session_key: str) -> bool:
        """
        End a specific session
        
        Args:
            session_key: Session key to end
            
        Returns:
            True if session was ended, False if not found
        """
        if session_key not in self.active_sessions:
            return False
        
        session = self.active_sessions[session_key]
        self.user_sessions[session.user_id].remove(session_key)
        if not self.user_sessions[session.user_id]:
            del self.user_sessions[session.user_id]
        
        del self.active_sessions[session_key]
        logger.info(f"Ended session {session_key}")
        return True
    
    def end_user_session(self, user_id: int, channel_id: int) -> bool:
        """
        End session for specific user in channel
        
        Args:
            user_id: Discord user ID
            channel_id: Discord channel ID
            
        Returns:
            True if session was ended, False if no active session
        """
        session_key = self._get_session_key(user_id, channel_id)
        return self.end_session(session_key)
    
    def get_user_sessions(self, user_id: int) -> List[ImageSession]:
        """
        Get all active sessions for a user
        
        Args:
            user_id: Discord user ID
            
        Returns:
            List of active sessions
        """
        self._cleanup_expired_sessions()
        
        sessions = []
        for session_key in self.user_sessions.get(user_id, []):
            if session_key in self.active_sessions:
                sessions.append(self.active_sessions[session_key])
        
        return sessions
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get conversation manager statistics
        
        Returns:
            Dictionary with statistics
        """
        self._cleanup_expired_sessions()
        
        total_generations = sum(session.generation_count for session in self.active_sessions.values())
        
        return {
            "active_sessions": len(self.active_sessions),
            "active_users": len(self.user_sessions),
            "total_generations": total_generations,
            "session_timeout": self.session_timeout
        }