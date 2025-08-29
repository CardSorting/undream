import time
from typing import Dict, Set
import logging

logger = logging.getLogger(__name__)

class CollisionPrevention:
    """Collision prevention system to prevent concurrent requests from the same user"""
    
    def __init__(self):
        """Initialize collision prevention system"""
        self.active_requests: Set[int] = set()
        self.request_start_time: Dict[int, float] = {}
        
    def can_make_request(self, user_id: int) -> bool:
        """
        Check if user can make a request (no active request)
        
        Args:
            user_id: Discord user ID
            
        Returns:
            True if user can make a request, False if already has active request
        """
        # Clean up any stale requests (older than 5 minutes)
        self._cleanup_stale_requests()
        
        if user_id in self.active_requests:
            logger.info(f"User {user_id} already has an active request")
            return False
        
        return True
    
    def start_request(self, user_id: int) -> None:
        """
        Mark that a user has started a request
        
        Args:
            user_id: Discord user ID
        """
        self.active_requests.add(user_id)
        self.request_start_time[user_id] = time.time()
        logger.info(f"Started request for user {user_id}")
    
    def complete_request(self, user_id: int) -> None:
        """
        Mark that a user's request is complete
        
        Args:
            user_id: Discord user ID
        """
        self.active_requests.discard(user_id)
        if user_id in self.request_start_time:
            duration = time.time() - self.request_start_time[user_id]
            logger.info(f"Completed request for user {user_id} in {duration:.2f} seconds")
            del self.request_start_time[user_id]
    
    def _cleanup_stale_requests(self) -> None:
        """Clean up requests that have been active for too long (5 minutes)"""
        current_time = time.time()
        stale_users = []
        
        for user_id, start_time in self.request_start_time.items():
            if current_time - start_time > 300:  # 5 minutes
                stale_users.append(user_id)
        
        for user_id in stale_users:
            logger.warning(f"Cleaning up stale request for user {user_id}")
            self.active_requests.discard(user_id)
            del self.request_start_time[user_id]
    
    def get_active_request_count(self) -> int:
        """
        Get the number of currently active requests
        
        Returns:
            Number of active requests
        """
        self._cleanup_stale_requests()
        return len(self.active_requests)
    
    def is_user_active(self, user_id: int) -> bool:
        """
        Check if a user has an active request
        
        Args:
            user_id: Discord user ID
            
        Returns:
            True if user has an active request
        """
        self._cleanup_stale_requests()
        return user_id in self.active_requests
    
    def get_stats(self) -> Dict:
        """
        Get general statistics about collision prevention
        
        Returns:
            Dictionary with statistics
        """
        self._cleanup_stale_requests()
        return {
            "active_requests": len(self.active_requests),
            "active_users": list(self.active_requests)
        }

# Backward compatibility alias
RateLimiter = CollisionPrevention
