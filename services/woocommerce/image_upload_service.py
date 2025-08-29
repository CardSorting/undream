"""
Image Upload Service - Handles WooCommerce/WordPress image uploads
Follows Single Responsibility Principle for image upload operations
Now with WordPress upload queue integration for collision prevention
Enhanced with authentication optimization to reduce pipeline failures
"""
import logging
import base64
import mimetypes
import aiohttp
import asyncio
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime
from ..wordpress_media_service import WordPressMediaService
# WordPressUploadQueue removed - now using unified job queue system
from .authentication_cache import AuthenticationCache

logger = logging.getLogger(__name__)

class ImageUploadResult:
    """Data class for image upload results"""
    def __init__(self, success: bool, image_data: Optional[List[Dict[str, Any]]] = None, 
                 error: Optional[str] = None, fallback_base64: Optional[str] = None):
        self.success = success
        self.image_data = image_data
        self.error = error
        self.fallback_base64 = fallback_base64

class ImageUploadService:
    """
    Handles image uploads to WordPress/WooCommerce
    Follows Single Responsibility Principle - only manages image uploads
    """
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str,
                 wp_username: Optional[str] = None, wp_password: Optional[str] = None):
        """
        Initialize image upload service
        
        Args:
            store_url: WordPress/WooCommerce store URL
            consumer_key: WooCommerce consumer key
            consumer_secret: WooCommerce consumer secret
            wp_username: WordPress username (optional)
            wp_password: WordPress application password (optional)
        """
        # Ensure URL has proper scheme
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        self.store_url = store_url
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        
        # Initialize WordPress media service with validation
        self.media_service = WordPressMediaService(
            store_url=store_url,
            username=wp_username,
            password=wp_password,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret
        )
        
        # Validate media service initialization
        if not self.media_service:
            logger.error("Failed to initialize WordPress media service")
        else:
            logger.info(f"WordPress media service initialized: username={bool(wp_username)}, password={bool(wp_password)}")
            # Test authentication immediately during initialization
            if wp_username and wp_password:
                can_upload, message = self.media_service.test_media_upload_permission()
                logger.info(f"WordPress upload permission test: {'✅' if can_upload else '❌'} {message}")
            else:
                logger.warning("WordPress credentials not provided - media uploads will use fallback")
        
        # WordPress upload queue removed - now using unified job queue system
        # self.wp_upload_queue = WordPressUploadQueue(
        #     wordpress_media_service=self.media_service,
        #     max_concurrent_uploads=2  # Limit concurrent uploads to prevent collisions
        # )
        
        # Initialize authentication cache
        self.auth_cache = AuthenticationCache()
        
        # Start the upload queue
        self._queue_started = False
        
        logger.info("Image upload service initialized with collision prevention and authentication optimization")
    
    async def start_upload_queue(self):
        """Start the WordPress upload queue if not already started"""
        if not self._queue_started:
            await self.wp_upload_queue.start()
            self._queue_started = True
            logger.info("WordPress upload queue started")
    
    async def stop_upload_queue(self):
        """Stop the WordPress upload queue"""
        if self._queue_started:
            await self.wp_upload_queue.stop()
            self._queue_started = False
            logger.info("WordPress upload queue stopped")
    
    async def upload_product_image_async(self, image_bytes: bytes, filename: str, 
                                       alt_text: str, title: str, user_id: int, 
                                       user_name: str, upload_type: str = "product") -> str:
        """
        Queue image for upload with collision prevention
        
        Args:
            image_bytes: Image data
            filename: Target filename
            alt_text: Alt text for accessibility
            title: Image title
            user_id: Discord user ID
            user_name: Discord username
            upload_type: Type of upload (product, mockup, original)
            
        Returns:
            Job ID for tracking upload status
        """
        # Ensure upload queue is started
        await self.start_upload_queue()
        
        # Add to upload queue with collision prevention
        job_id = await self.wp_upload_queue.add_upload_job(
            image_bytes=image_bytes,
            filename=filename,
            user_id=user_id,
            user_name=user_name,
            upload_type=upload_type,
            alt_text=alt_text,
            title=title,
            priority=1 if upload_type == "product" else 2  # Product images have higher priority
        )
        
        logger.info(f"Queued {upload_type} image upload for {user_name}: {job_id}")
        return job_id
    
    def get_upload_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get status of an upload job"""
        return self.wp_upload_queue.get_upload_status(job_id)
    
    async def upload_product_image(self, image_bytes: bytes, filename: str, 
                                  alt_text: str, title: str) -> ImageUploadResult:
        """
        Upload image for WooCommerce product with multiple fallback strategies
        
        Args:
            image_bytes: Image data
            filename: Target filename
            alt_text: Alt text for accessibility
            title: Image title
            
        Returns:
            ImageUploadResult with upload status and data
        """
        try:
            # Attempt WordPress media library upload
            media_result = await self._upload_to_wordpress_media(
                image_bytes, filename, alt_text, title
            )
            
            if media_result:
                return ImageUploadResult(
                    success=True,
                    image_data=[{
                        'id': media_result['id'],
                        'src': media_result['url'],
                        'name': title,
                        'alt': alt_text
                    }]
                )
            
            # Fallback to base64 embedding
            logger.info("WordPress upload failed, using base64 fallback")
            image_base64 = base64.b64encode(image_bytes).decode('utf-8')
            
            return ImageUploadResult(
                success=False,
                fallback_base64=image_base64,
                error="WordPress upload failed, using embedded image"
            )
            
        except Exception as e:
            logger.error(f"Image upload failed completely: {e}")
            # Emergency base64 fallback
            try:
                image_base64 = base64.b64encode(image_bytes).decode('utf-8')
                return ImageUploadResult(
                    success=False,
                    fallback_base64=image_base64,
                    error=f"Upload failed: {str(e)}"
                )
            except Exception as base64_error:
                logger.error(f"Even base64 fallback failed: {base64_error}")
                return ImageUploadResult(
                    success=False,
                    error=f"Complete upload failure: {str(e)}"
                )
    
    async def _upload_to_wordpress_media(self, image_bytes: bytes, filename: str,
                                         alt_text: str, title: str) -> Optional[Dict[str, Any]]:
        """
        Upload image to WordPress media library
        
        Args:
            image_bytes: Image data
            filename: Target filename
            alt_text: Alt text for accessibility
            title: Image title
            
        Returns:
            Media info dictionary or None if failed
        """
        try:
            # Prepare filename and MIME type
            if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                filename += '.png'
            
            mime_type, _ = mimetypes.guess_type(filename)
            if not mime_type:
                mime_type = 'image/png'
            
            # Create unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_filename = f"{timestamp}_{filename}"
            
            # WordPress REST API endpoint
            upload_url = f"{self.store_url}/wp-json/wp/v2/media"
            
            # Prepare headers
            headers = {
                'Content-Type': mime_type,
                'Content-Disposition': f'attachment; filename="{unique_filename}"',
            }
            
            # Request parameters
            params = {
                'title': title,
                'alt_text': alt_text,
                'caption': f"AI Generated Image - {title}",
                'description': f"Uploaded on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            }
            
            # Get authentication methods with smart ordering
            auth_methods = self._get_smart_auth_methods()
            
            if not auth_methods:
                logger.warning("No authentication methods available")
                return None
            
            logger.info(f"Attempting WordPress upload with {len(auth_methods)} authentication methods")
            
            # Use aiohttp for async requests to prevent Discord heartbeat blocking
            async with aiohttp.ClientSession() as session:
                for i, (auth_name, auth_creds) in enumerate(auth_methods, 1):
                    try:
                        logger.info(f"Trying {auth_name} (method {i}/{len(auth_methods)})")
                        
                        # Prepare aiohttp auth
                        auth = aiohttp.BasicAuth(auth_creds[0], auth_creds[1])
                        
                        async with session.post(
                            upload_url,
                            headers=headers,
                            params=params,
                            data=image_bytes,
                            auth=auth,
                            timeout=aiohttp.ClientTimeout(total=20)  # Reduced timeout
                        ) as response:
                            
                            logger.info(f"{auth_name} response: {response.status}")
                            
                            if response.status == 201:
                                media_info = await response.json()
                                logger.info(f"✅ Successfully uploaded image using {auth_name}")
                                
                                # Cache successful method
                                self.auth_cache.record_success(auth_name)
                                
                                return {
                                    'id': media_info['id'],
                                    'url': media_info['source_url'],
                                    'title': media_info['title']['rendered'],
                                    'alt_text': media_info.get('alt_text', ''),
                                    'filename': unique_filename,
                                    'mime_type': media_info['mime_type']
                                }
                            else:
                                response_text = await response.text()
                                logger.warning(f"❌ {auth_name} failed: {response.status}")
                                logger.warning(f"   Response: {response_text[:200]}...")
                                
                                # Cache failed method
                                self.auth_cache.record_failure(auth_name)
                    
                    except aiohttp.ClientError as req_error:
                        logger.warning(f"❌ {auth_name} request failed: {req_error}")
                        self.auth_cache.record_failure(auth_name)
                    except Exception as auth_error:
                        logger.warning(f"❌ {auth_name} unexpected error: {auth_error}")
                        self.auth_cache.record_failure(auth_name)
            
            logger.warning("All WordPress authentication methods failed")
            return None
            
        except Exception as e:
            logger.error(f"WordPress media upload error: {e}")
            return None
    
    def _get_smart_auth_methods(self) -> List[Tuple[str, Tuple[str, str]]]:
        """
        Get authentication methods ordered by success probability using cache
        
        Returns:
            List of (auth_name, auth_credentials) tuples ordered by success probability
        """
        all_methods = []
        
        # WordPress application password
        if self.media_service and self.media_service.username and self.media_service.password:
            all_methods.append((
                'WordPress Application Password',
                (self.media_service.username, self.media_service.password)
            ))
        
        # WooCommerce consumer credentials
        if self.consumer_key and self.consumer_secret:
            all_methods.append((
                'WooCommerce Consumer Key',
                (self.consumer_key, self.consumer_secret)
            ))
        
        if not all_methods:
            logger.warning("No authentication methods available")
            return []
        
        # Get preferred method from cache
        preferred_method = self.auth_cache.get_preferred_method()
        
        # Reorder methods to put preferred method first
        ordered_methods = []
        
        # Add preferred method first (if available and not failed)
        if preferred_method:
            for method_name, method_creds in all_methods:
                if method_name == preferred_method and not self.auth_cache.is_method_failed(method_name):
                    ordered_methods.append((method_name, method_creds))
                    logger.info(f"Using cached preferred method: {method_name}")
                    break
        
        # Add remaining methods (excluding failed ones first)
        for method_name, method_creds in all_methods:
            if (method_name, method_creds) not in ordered_methods:
                if not self.auth_cache.is_method_failed(method_name):
                    ordered_methods.append((method_name, method_creds))
        
        # Add failed methods last (as last resort)
        for method_name, method_creds in all_methods:
            if (method_name, method_creds) not in ordered_methods:
                ordered_methods.append((method_name, method_creds))
                logger.debug(f"Adding previously failed method as fallback: {method_name}")
        
        logger.info(f"Authentication methods ordered by success probability: {len(ordered_methods)}")
        return ordered_methods
    
    def _get_auth_methods(self) -> List[Tuple[str, Tuple[str, str]]]:
        """
        Legacy method - kept for backward compatibility
        """
        return self._get_smart_auth_methods()
    
    def validate_image_data(self, image_bytes: bytes) -> Tuple[bool, Optional[str]]:
        """
        Validate image data before upload
        
        Args:
            image_bytes: Image data to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not image_bytes:
            return False, "No image data provided"
        
        if len(image_bytes) == 0:
            return False, "Empty image data"
        
        # Check if it looks like image data (basic validation)
        image_headers = [
            b'\x89PNG',  # PNG
            b'\xff\xd8\xff',  # JPEG
            b'GIF87a',  # GIF87a
            b'GIF89a',  # GIF89a
            b'RIFF',  # WebP (starts with RIFF)
        ]
        
        is_valid_image = any(image_bytes.startswith(header) for header in image_headers)
        if not is_valid_image:
            return False, "Invalid image format detected"
        
        # Check size limits (e.g., 10MB max)
        max_size = 10 * 1024 * 1024  # 10MB
        if len(image_bytes) > max_size:
            return False, f"Image too large: {len(image_bytes)} bytes (max: {max_size})"
        
        return True, None
    
    def get_upload_capabilities(self) -> Dict[str, bool]:
        """
        Get current upload capabilities
        
        Returns:
            Dictionary of capability flags
        """
        return {
            'wordpress_media_upload': bool(self.media_service.username and self.media_service.password),
            'woocommerce_auth': bool(self.consumer_key and self.consumer_secret),
            'base64_fallback': True
        }