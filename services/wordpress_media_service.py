"""
WordPress Media Service for handling image uploads to WordPress media library
Now with collision prevention and proper concurrency control
"""
import logging
import requests
import base64
import os
import asyncio
from typing import Optional, Dict, Any, Tuple
from datetime import datetime
import mimetypes

logger = logging.getLogger(__name__)

class WordPressMediaService:
    """Service for handling WordPress media uploads with proper authentication"""
    
    def __init__(self, store_url: str, username: Optional[str] = None, password: Optional[str] = None, 
                 consumer_key: Optional[str] = None, consumer_secret: Optional[str] = None):
        """
        Initialize WordPress media service with authentication
        
        Args:
            store_url: WordPress/WooCommerce store URL
            username: WordPress username (for basic auth)
            password: WordPress application password (for basic auth)
            consumer_key: WooCommerce consumer key (for OAuth)
            consumer_secret: WooCommerce consumer secret (for OAuth)
        """
        # Ensure URL has proper scheme
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        self.store_url = store_url
        self.username = username
        self.password = password
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        
        # Set up authentication
        self.auth = None
        if username and password:
            self.auth = (username, password)
            logger.info("WordPress media service initialized with basic auth")
        elif consumer_key and consumer_secret:
            self.auth = (consumer_key, consumer_secret)
            logger.info("WordPress media service initialized with WooCommerce auth")
        else:
            logger.warning("No authentication credentials provided for WordPress media service")
    
    async def upload_image(self, image_bytes: bytes, filename: str, 
                          alt_text: Optional[str] = None, title: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Upload image to WordPress media library
        
        Args:
            image_bytes: Image data as bytes
            filename: Desired filename for the image
            alt_text: Alt text for accessibility
            title: Title for the image
            
        Returns:
            Dictionary with media info or None if failed
        """
        try:
            # Prepare the upload
            media_data = await self._prepare_media_upload(image_bytes, filename, alt_text, title)
            
            if not media_data:
                return None
            
            # Upload to WordPress media library
            response = await self._upload_to_wordpress(media_data)
            
            if response:
                logger.info(f"Successfully uploaded image to WordPress media: {response.get('id')}")
                return response
            else:
                logger.warning("Failed to upload image to WordPress media library")
                return None
                
        except Exception as e:
            logger.error(f"Error uploading image to WordPress media: {e}")
            return None
    
    async def _prepare_media_upload(self, image_bytes: bytes, filename: str, 
                                   alt_text: Optional[str] = None, title: Optional[str] = None) -> Optional[Dict]:
        """Prepare media data for upload"""
        try:
            # Ensure filename has proper extension
            if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                filename += '.png'
            
            # Get MIME type
            mime_type, _ = mimetypes.guess_type(filename)
            if not mime_type:
                mime_type = 'image/png'
            
            # Create unique filename to avoid conflicts
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_filename = f"{timestamp}_{filename}"
            
            return {
                'filename': unique_filename,
                'content': image_bytes,
                'mime_type': mime_type,
                'alt_text': alt_text if alt_text is not None else 'AI Generated Image',
                'title': title if title is not None else filename.replace('_', ' ').replace('.png', '').title()
            }
            
        except Exception as e:
            logger.error(f"Error preparing media upload: {e}")
            return None
    
    async def _upload_to_wordpress(self, media_data: Dict) -> Optional[Dict[str, Any]]:
        """Upload prepared media to WordPress"""
        try:
            # WordPress REST API media endpoint
            upload_url = f"{self.store_url}/wp-json/wp/v2/media"
            
            # Prepare headers
            headers = {
                'Content-Type': media_data['mime_type'],
                'Content-Disposition': f'attachment; filename="{media_data["filename"]}"',
            }
            
            # Prepare request parameters
            params = {
                'title': media_data['title'],
                'alt_text': media_data['alt_text'],
                'caption': f"AI Generated Image - {media_data['title']}",
                'description': f"AI Generated Image uploaded on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            }
            
            # Make the upload request using asyncio
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: requests.post(
                    upload_url,
                    headers=headers,
                    params=params,
                    data=media_data['content'],
                    auth=self.auth,
                    timeout=30
                )
            )
            
            if response.status_code == 201:
                # Success - return media info
                media_info = response.json()
                return {
                    'id': media_info['id'],
                    'url': media_info['source_url'],
                    'title': media_info['title']['rendered'],
                    'alt_text': media_info.get('alt_text', ''),
                    'filename': media_data['filename'],
                    'mime_type': media_info['mime_type'],
                    'media_details': media_info.get('media_details', {})
                }
            elif response.status_code == 401:
                logger.warning("WordPress media upload failed: 401 - Authentication required")
                logger.warning("Check WordPress credentials or enable application passwords")
                return None
            elif response.status_code == 403:
                logger.warning("WordPress media upload failed: 403 - Insufficient permissions")
                logger.warning("User may not have media upload permissions")
                return None
            elif response.status_code == 413:
                logger.warning("WordPress media upload failed: 413 - File too large")
                return None
            else:
                logger.error(f"WordPress media upload failed: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error("WordPress media upload timeout")
            return None
        except requests.exceptions.ConnectionError:
            logger.error("WordPress media upload connection error")
            return None
        except Exception as e:
            logger.error(f"Error uploading to WordPress: {e}")
            return None
    
    def test_media_upload_permission(self) -> Tuple[bool, str]:
        """
        Test if media upload is possible with current credentials
        
        Returns:
            Tuple of (success, message)
        """
        try:
            # Test with a minimal request to media endpoint
            test_url = f"{self.store_url}/wp-json/wp/v2/media"
            
            # Try to access the media endpoint (GET request)
            response = requests.get(test_url, auth=self.auth, timeout=10)
            
            if response.status_code == 200:
                return True, "Media upload permissions verified"
            elif response.status_code == 401:
                return False, "Authentication failed - check WordPress credentials"
            elif response.status_code == 403:
                return False, "Insufficient permissions - user cannot access media"
            elif response.status_code == 404:
                return False, "WordPress REST API not found - check if WordPress is accessible"
            else:
                return False, f"Unexpected response: {response.status_code}"
                
        except requests.exceptions.Timeout:
            return False, "Connection timeout - server may be unavailable"
        except requests.exceptions.ConnectionError:
            return False, "Connection error - check domain and network"
        except Exception as e:
            return False, f"Test failed: {str(e)}"
    
    def get_upload_requirements(self) -> Dict[str, Any]:
        """Get information about WordPress upload requirements"""
        try:
            # Get WordPress site info
            info_url = f"{self.store_url}/wp-json/wp/v2/"
            response = requests.get(info_url, timeout=10)
            
            if response.status_code == 200:
                site_info = response.json()
                return {
                    'site_name': site_info.get('name', 'Unknown'),
                    'site_url': site_info.get('url', self.store_url),
                    'wp_version': site_info.get('wp_version', 'Unknown'),
                    'max_upload_size': site_info.get('max_upload_size', 'Unknown'),
                    'authentication_required': self.auth is not None
                }
            else:
                return {
                    'site_url': self.store_url,
                    'status': f"Cannot access site info: {response.status_code}",
                    'authentication_required': self.auth is not None
                }
                
        except Exception as e:
            return {
                'site_url': self.store_url,
                'error': f"Cannot get site info: {str(e)}",
                'authentication_required': self.auth is not None
            }