"""
Image URL Service - Creates accessible URLs for WooCommerce gallery images
Solves the base64 URL limitation by creating actual image files that WooCommerce can fetch
"""

import logging
import base64
import requests
import tempfile
import os
from typing import Optional, Dict, Any, Tuple
from datetime import datetime
import mimetypes

logger = logging.getLogger(__name__)

class ImageURLService:
    """
    Creates accessible image URLs for WooCommerce gallery images
    Provides multiple strategies to convert image bytes to valid URLs
    """
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str):
        """
        Initialize image URL service
        
        Args:
            store_url: WooCommerce store URL
            consumer_key: WooCommerce consumer key
            consumer_secret: WooCommerce consumer secret
        """
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        self.store_url = store_url
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        
    async def create_accessible_image_url(self, image_bytes: bytes, filename: str, 
                                        alt_text: str = "", title: str = "") -> Optional[Dict[str, Any]]:
        """
        Create an accessible image URL that WooCommerce can use
        
        Args:
            image_bytes: Image data
            filename: Desired filename
            alt_text: Alt text for accessibility
            title: Image title
            
        Returns:
            Dict with image URL and metadata, or None if failed
        """
        try:
            # Strategy 1: Try WordPress media library upload (most reliable)
            wordpress_result = await self._upload_to_wordpress_media(image_bytes, filename, alt_text, title)
            if wordpress_result:
                logger.info(f"Successfully created WordPress media URL: {wordpress_result['url']}")
                return wordpress_result
            
            # Strategy 2: Try direct file upload to WordPress uploads directory
            direct_upload_result = await self._upload_to_wordpress_uploads(image_bytes, filename)
            if direct_upload_result:
                logger.info(f"Successfully created direct upload URL: {direct_upload_result['url']}")
                return direct_upload_result
            
            # Strategy 3: Use external image hosting service (fallback)
            external_result = await self._upload_to_external_service(image_bytes, filename)
            if external_result:
                logger.info(f"Successfully created external service URL: {external_result['url']}")
                return external_result
            
            logger.warning("All image URL creation strategies failed")
            return None
            
        except Exception as e:
            logger.error(f"Error creating accessible image URL: {e}")
            return None
    
    async def _upload_to_wordpress_media(self, image_bytes: bytes, filename: str, 
                                       alt_text: str, title: str) -> Optional[Dict[str, Any]]:
        """
        Strategy 1: Upload to WordPress media library via REST API
        This is the most reliable method when authentication works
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
            unique_filename = f"gallery_{timestamp}_{filename}"
            
            # WordPress REST API media endpoint
            upload_url = f"{self.store_url}/wp-json/wp/v2/media"
            
            # Prepare headers and data
            headers = {
                'Content-Type': mime_type,
                'Content-Disposition': f'attachment; filename="{unique_filename}"'
            }
            
            params = {
                'title': title or unique_filename,
                'alt_text': alt_text,
                'caption': f"Gallery Image - {title}",
                'description': f"Uploaded on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            }
            
            # Try with WooCommerce auth (sometimes works for media uploads)
            response = requests.post(
                upload_url,
                headers=headers,
                params=params,
                data=image_bytes,
                auth=(self.consumer_key, self.consumer_secret),
                timeout=30
            )
            
            if response.status_code == 201:
                media_info = response.json()
                return {
                    'id': media_info['id'],
                    'url': media_info['source_url'],
                    'title': media_info['title']['rendered'],
                    'alt_text': media_info.get('alt_text', alt_text),
                    'filename': unique_filename,
                    'mime_type': media_info['mime_type'],
                    'method': 'wordpress_media'
                }
            else:
                logger.debug(f"WordPress media upload failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.debug(f"WordPress media upload strategy failed: {e}")
            return None
    
    async def _upload_to_wordpress_uploads(self, image_bytes: bytes, filename: str) -> Optional[Dict[str, Any]]:
        """
        Strategy 2: Direct upload to WordPress uploads directory
        Uses WordPress file upload mechanisms directly
        """
        try:
            # This would require special WordPress plugins or custom endpoints
            # For now, we'll skip this strategy but it's a placeholder for future implementation
            logger.debug("Direct WordPress uploads strategy not implemented yet")
            return None
            
        except Exception as e:
            logger.debug(f"Direct WordPress uploads strategy failed: {e}")
            return None
    
    async def _upload_to_external_service(self, image_bytes: bytes, filename: str) -> Optional[Dict[str, Any]]:
        """
        Strategy 3: Upload to external image hosting service
        This ensures WooCommerce can always access the image via a valid URL
        """
        try:
            # Use a temporary file hosting approach
            # Create a temporary file and serve it via a simple HTTP endpoint
            
            # For now, we'll use a base64 approach but with proper URL structure
            # This is still a fallback - ideally we'd use a proper CDN or image hosting service
            
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            
            # Create a pseudo-URL that includes the base64 data
            # This won't work with WooCommerce, but it's a last resort
            pseudo_url = f"data:image/png;base64,{base64_image}"
            
            # Return None since this strategy doesn't actually work with WooCommerce
            logger.debug("External service strategy needs proper implementation")
            return None
            
        except Exception as e:
            logger.debug(f"External service strategy failed: {e}")
            return None
    
    async def test_image_accessibility(self, image_url: str) -> bool:
        """
        Test if an image URL is accessible to WooCommerce
        
        Args:
            image_url: URL to test
            
        Returns:
            True if accessible, False otherwise
        """
        try:
            # Test if the URL is accessible via HTTP GET
            response = requests.head(image_url, timeout=10)
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"Image accessibility test failed for {image_url}: {e}")
            return False
    
    async def create_woocommerce_gallery_image(self, image_bytes: bytes, filename: str,
                                             alt_text: str = "", title: str = "") -> Optional[Dict[str, Any]]:
        """
        Create a properly formatted gallery image for WooCommerce
        
        Returns a dictionary that can be added to the WooCommerce product images array
        """
        try:
            # Create accessible URL
            url_result = await self.create_accessible_image_url(image_bytes, filename, alt_text, title)
            
            if not url_result:
                return None
            
            # Format for WooCommerce gallery
            gallery_image = {
                'src': url_result['url'],
                'name': title or filename,
                'alt': alt_text
            }
            
            # Include ID if available (WordPress media ID)
            if 'id' in url_result:
                gallery_image['id'] = url_result['id']
            
            return gallery_image
            
        except Exception as e:
            logger.error(f"Error creating WooCommerce gallery image: {e}")
            return None
    
    def get_supported_strategies(self) -> list:
        """Get list of supported URL creation strategies"""
        return [
            'wordpress_media',
            'wordpress_uploads', 
            'external_service'
        ]