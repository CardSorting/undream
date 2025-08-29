"""
Simple Authentication Cache - Reduces pipeline failures by caching working auth methods
"""

import logging
import json
import os
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class AuthenticationCache:
    """Simple cache for working authentication methods"""
    
    def __init__(self):
        self.cache_file = 'wp_auth_cache.json'
        self.cache = self._load_cache()
        
    def _load_cache(self) -> Dict[str, Any]:
        """Load cache from file"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.debug(f"Could not load auth cache: {e}")
        
        return {
            'working_method': None,
            'last_success': None,
            'failures': []
        }
    
    def _save_cache(self):
        """Save cache to file"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f, indent=2)
        except Exception as e:
            logger.debug(f"Could not save auth cache: {e}")
    
    def get_preferred_method(self) -> Optional[str]:
        """Get the preferred authentication method"""
        working_method = self.cache.get('working_method')
        last_success = self.cache.get('last_success')
        
        # If we have a working method and it's recent (within 24 hours), use it
        if working_method and last_success:
            try:
                last_success_time = datetime.fromisoformat(last_success)
                if datetime.now() - last_success_time < timedelta(hours=24):
                    return working_method
            except Exception:
                pass
        
        return None
    
    def record_success(self, method: str):
        """Record successful authentication"""
        self.cache['working_method'] = method
        self.cache['last_success'] = datetime.now().isoformat()
        
        # Remove from failures list if present
        if method in self.cache['failures']:
            self.cache['failures'].remove(method)
        
        self._save_cache()
        logger.info(f"✅ Cached successful auth method: {method}")
    
    def record_failure(self, method: str):
        """Record failed authentication"""
        if method not in self.cache['failures']:
            self.cache['failures'].append(method)
        
        # If this was our working method, clear it
        if self.cache['working_method'] == method:
            self.cache['working_method'] = None
            self.cache['last_success'] = None
        
        self._save_cache()
        logger.warning(f"❌ Cached failed auth method: {method}")
    
    def is_method_failed(self, method: str) -> bool:
        """Check if a method has recently failed"""
        return method in self.cache.get('failures', [])
    
    def clear_cache(self):
        """Clear the authentication cache"""
        self.cache = {
            'working_method': None,
            'last_success': None,
            'failures': []
        }
        self._save_cache()
        logger.info("Authentication cache cleared")