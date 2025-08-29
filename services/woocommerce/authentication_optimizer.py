"""
Authentication Optimizer Service - Optimizes authentication method selection
Reduces pipeline failures by using smart authentication method selection
"""

import logging
import asyncio
import aiohttp
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime, timedelta
import json
import os

logger = logging.getLogger(__name__)

class AuthenticationOptimizer:
    """
    Optimizes authentication method selection for WooCommerce/WordPress uploads
    Reduces failures by caching successful methods and avoiding known failures
    """
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str,
                 wp_username: Optional[str] = None, wp_password: Optional[str] = None):
        """
        Initialize authentication optimizer
        
        Args:
            store_url: WordPress/WooCommerce store URL
            consumer_key: WooCommerce consumer key
            consumer_secret: WooCommerce consumer secret
            wp_username: WordPress username (optional)
            wp_password: WordPress application password (optional)
        """
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        self.store_url = store_url
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        self.wp_username = wp_username
        self.wp_password = wp_password
        
        # Authentication cache
        self.auth_cache = {
            'last_successful_method': None,
            'last_validation_time': None,
            'method_success_rates': {
                'wordpress_app_password': {'successes': 0, 'failures': 0, 'last_attempt': None},
                'woocommerce_consumer_key': {'successes': 0, 'failures': 0, 'last_attempt': None}
            },
            'validation_interval': 3600  # Re-validate every hour
        }
        
        # Load existing cache if available
        self._load_auth_cache()
        
        logger.info("Authentication optimizer initialized")
    
    def _load_auth_cache(self):
        """Load authentication cache from file"""
        cache_file = 'auth_cache.json'
        try:
            if os.path.exists(cache_file):
                with open(cache_file, 'r') as f:
                    saved_cache = json.load(f)
                    self.auth_cache.update(saved_cache)
                    logger.info("Authentication cache loaded from file")
        except Exception as e:
            logger.warning(f"Could not load auth cache: {e}")
    
    def _save_auth_cache(self):
        """Save authentication cache to file"""
        cache_file = 'auth_cache.json'
        try:
            # Convert datetime objects to strings for JSON serialization
            cache_to_save = {}
            for key, value in self.auth_cache.items():
                if key == 'method_success_rates':
                    cache_to_save[key] = {}
                    for method, stats in value.items():
                        cache_to_save[key][method] = {
                            'successes': stats['successes'],
                            'failures': stats['failures'],
                            'last_attempt': stats['last_attempt'].isoformat() if stats['last_attempt'] else None
                        }
                elif key == 'last_validation_time':
                    cache_to_save[key] = value.isoformat() if value else None
                else:
                    cache_to_save[key] = value
            
            with open(cache_file, 'w') as f:
                json.dump(cache_to_save, f, indent=2)
                logger.debug("Authentication cache saved to file")
        except Exception as e:
            logger.warning(f"Could not save auth cache: {e}")
    
    async def get_optimal_auth_method(self) -> Optional[Tuple[str, Tuple[str, str]]]:
        """
        Get the optimal authentication method based on success rates and cache
        
        Returns:
            Tuple of (method_name, (username, password)) or None if no method available
        """
        # Check if we need to validate authentication methods
        if await self._should_validate_methods():
            await self._validate_auth_methods()
        
        # Get methods sorted by success rate
        methods = self._get_methods_by_success_rate()
        
        if not methods:
            logger.warning("No authentication methods available")
            return None
        
        # Return the best method
        best_method = methods[0]
        logger.info(f"Selected optimal authentication method: {best_method[0]}")
        return best_method
    
    async def _should_validate_methods(self) -> bool:
        """Check if authentication methods need validation"""
        if not self.auth_cache['last_validation_time']:
            return True
        
        last_validation = self.auth_cache['last_validation_time']
        if isinstance(last_validation, str):
            last_validation = datetime.fromisoformat(last_validation)
        
        validation_interval = timedelta(seconds=self.auth_cache['validation_interval'])
        return datetime.now() - last_validation > validation_interval
    
    async def _validate_auth_methods(self):
        """Validate all available authentication methods"""
        logger.info("Validating authentication methods...")
        
        # Test WordPress Application Password
        if self.wp_username and self.wp_password:
            success = await self._test_wordpress_auth()
            self._update_method_stats('wordpress_app_password', success)
        
        # Test WooCommerce Consumer Key
        if self.consumer_key and self.consumer_secret:
            success = await self._test_woocommerce_auth()
            self._update_method_stats('woocommerce_consumer_key', success)
        
        self.auth_cache['last_validation_time'] = datetime.now()
        self._save_auth_cache()
        
        logger.info("Authentication method validation completed")
    
    async def _test_wordpress_auth(self) -> bool:
        """Test WordPress Application Password authentication"""
        try:
            # Test with a lightweight endpoint first
            auth_url = f"{self.store_url}/wp-json/wp/v2/users/me"
            
            async with aiohttp.ClientSession() as session:
                if self.wp_username and self.wp_password:
                    auth = aiohttp.BasicAuth(self.wp_username, self.wp_password)
                    
                    async with session.get(auth_url, auth=auth, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        logger.info("✅ WordPress Application Password authentication successful")
                        return True
                    else:
                        logger.warning(f"❌ WordPress Application Password failed: {response.status}")
                        return False
                        
        except Exception as e:
            logger.warning(f"WordPress auth test failed: {e}")
            return False
    
    async def _test_woocommerce_auth(self) -> bool:
        """Test WooCommerce Consumer Key authentication"""
        try:
            # Test with WooCommerce products endpoint
            products_url = f"{self.store_url}/wp-json/wc/v3/products"
            
            async with aiohttp.ClientSession() as session:
                auth = aiohttp.BasicAuth(self.consumer_key, self.consumer_secret)
                
                async with session.get(products_url, auth=auth, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        logger.info("✅ WooCommerce Consumer Key authentication successful")
                        return True
                    else:
                        logger.warning(f"❌ WooCommerce Consumer Key failed: {response.status}")
                        return False
                        
        except Exception as e:
            logger.warning(f"WooCommerce auth test failed: {e}")
            return False
    
    def _update_method_stats(self, method_name: str, success: bool):
        """Update success/failure statistics for an authentication method"""
        if method_name not in self.auth_cache['method_success_rates']:
            self.auth_cache['method_success_rates'][method_name] = {
                'successes': 0, 'failures': 0, 'last_attempt': None
            }
        
        stats = self.auth_cache['method_success_rates'][method_name]
        
        if success:
            stats['successes'] += 1
            self.auth_cache['last_successful_method'] = method_name
        else:
            stats['failures'] += 1
        
        stats['last_attempt'] = datetime.now()
        
        # Update cache
        self._save_auth_cache()
    
    def _get_methods_by_success_rate(self) -> List[Tuple[str, Tuple[str, str]]]:
        """Get authentication methods sorted by success rate"""
        methods = []
        
        # WordPress Application Password
        if self.wp_username and self.wp_password:
            methods.append(('wordpress_app_password', (self.wp_username, self.wp_password)))
        
        # WooCommerce Consumer Key  
        if self.consumer_key and self.consumer_secret:
            methods.append(('woocommerce_consumer_key', (self.consumer_key, self.consumer_secret)))
        
        # Sort by success rate
        def get_success_rate(method_name):
            stats = self.auth_cache['method_success_rates'].get(method_name, {})
            successes = stats.get('successes', 0)
            failures = stats.get('failures', 0)
            total = successes + failures
            
            if total == 0:
                return 0.5  # Neutral rating for untested methods
            
            return successes / total
        
        # Sort methods by success rate (highest first)
        methods.sort(key=lambda x: get_success_rate(x[0]), reverse=True)
        
        return methods
    
    def record_upload_result(self, method_name: str, success: bool):
        """Record the result of an upload attempt"""
        self._update_method_stats(method_name, success)
        
        if success:
            logger.info(f"✅ Upload successful with {method_name}")
        else:
            logger.warning(f"❌ Upload failed with {method_name}")
    
    def get_auth_statistics(self) -> Dict[str, Any]:
        """Get authentication statistics for monitoring"""
        stats = {
            'last_successful_method': self.auth_cache['last_successful_method'],
            'last_validation_time': self.auth_cache['last_validation_time'],
            'method_stats': {}
        }
        
        for method_name, method_stats in self.auth_cache['method_success_rates'].items():
            successes = method_stats.get('successes', 0)
            failures = method_stats.get('failures', 0)
            total = successes + failures
            success_rate = (successes / total) if total > 0 else 0
            
            stats['method_stats'][method_name] = {
                'successes': successes,
                'failures': failures,
                'success_rate': success_rate,
                'last_attempt': method_stats.get('last_attempt')
            }
        
        return stats
    
    async def force_revalidation(self):
        """Force immediate revalidation of all authentication methods"""
        logger.info("Forcing authentication method revalidation...")
        await self._validate_auth_methods()
    
    def reset_cache(self):
        """Reset authentication cache (useful for testing)"""
        self.auth_cache = {
            'last_successful_method': None,
            'last_validation_time': None,
            'method_success_rates': {
                'wordpress_app_password': {'successes': 0, 'failures': 0, 'last_attempt': None},
                'woocommerce_consumer_key': {'successes': 0, 'failures': 0, 'last_attempt': None}
            },
            'validation_interval': 3600
        }
        self._save_auth_cache()
        logger.info("Authentication cache reset")