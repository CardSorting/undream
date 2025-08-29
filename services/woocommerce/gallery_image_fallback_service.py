"""
Gallery Image Fallback Service - Alternative solutions for WooCommerce gallery images
Provides multiple fallback strategies when WordPress authentication fails
"""

import logging
import base64
import tempfile
import os
import requests
from typing import Optional, Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)

class GalleryImageFallbackService:
    """
    Provides alternative strategies for adding gallery images when WordPress authentication fails
    """
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str):
        """
        Initialize fallback service
        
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
        
    async def add_gallery_image_with_fallbacks(self, product_id: int, image_bytes: bytes, 
                                             image_title: str, alt_text: str) -> Dict[str, Any]:
        """
        Add gallery image using multiple fallback strategies
        
        Args:
            product_id: WooCommerce product ID
            image_bytes: Image data
            image_title: Image title
            alt_text: Alt text for accessibility
            
        Returns:
            Dict with success status and method used
        """
        result = {
            'success': False,
            'method_used': None,
            'error': None,
            'fallback_applied': False
        }
        
        try:
            # Strategy 1: Enhanced description with embedded image
            strategy1_result = await self._strategy_enhanced_description(product_id, image_bytes, image_title)
            if strategy1_result['success']:
                result.update(strategy1_result)
                result['method_used'] = 'enhanced_description'
                return result
            
            # Strategy 2: Additional product attributes with image data
            strategy2_result = await self._strategy_product_attributes(product_id, image_bytes, image_title)
            if strategy2_result['success']:
                result.update(strategy2_result)
                result['method_used'] = 'product_attributes'
                return result
            
            # Strategy 3: Custom meta fields with base64 data
            strategy3_result = await self._strategy_custom_meta(product_id, image_bytes, image_title, alt_text)
            if strategy3_result['success']:
                result.update(strategy3_result)
                result['method_used'] = 'custom_meta'
                return result
            
            # All strategies failed
            result['error'] = 'All fallback strategies failed'
            logger.warning(f"All gallery image fallback strategies failed for product {product_id}")
            
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"Error in gallery image fallback service: {e}")
        
        return result
    
    async def _strategy_enhanced_description(self, product_id: int, image_bytes: bytes, 
                                           image_title: str) -> Dict[str, Any]:
        """
        Strategy 1: Add image to product description as embedded base64
        
        This creates a richer product description with the additional image
        """
        try:
            # Get current product
            product_response = requests.get(
                f"{self.store_url}/wp-json/wc/v3/products/{product_id}",
                auth=(self.consumer_key, self.consumer_secret),
                timeout=30
            )
            
            if product_response.status_code != 200:
                return {'success': False, 'error': f'Failed to get product: {product_response.status_code}'}
            
            product_data = product_response.json()
            current_description = product_data.get('description', '')
            
            # Create base64 image
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            image_format = 'png'  # Default to PNG
            
            # Enhanced description with embedded image
            additional_section = f"""
            <div class="additional-artwork-section" style="margin-top: 20px; padding: 15px; border: 1px solid #ddd; border-radius: 5px;">
                <h3 style="color: #333; margin-bottom: 10px;">📎 Original Artwork Design</h3>
                <p style="color: #666; margin-bottom: 15px;">{image_title}</p>
                <img src="data:image/{image_format};base64,{base64_image}" 
                     alt="{image_title}" 
                     style="max-width: 100%; height: auto; border-radius: 3px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);" 
                     title="{image_title}">
                <p style="font-size: 12px; color: #999; margin-top: 10px;">
                    <em>This is the original AI-generated artwork used to create this product.</em>
                </p>
            </div>
            """
            
            # Combine descriptions
            new_description = current_description + additional_section
            
            # Update product
            update_data = {'description': new_description}
            update_response = requests.put(
                f"{self.store_url}/wp-json/wc/v3/products/{product_id}",
                json=update_data,
                auth=(self.consumer_key, self.consumer_secret),
                timeout=30
            )
            
            if update_response.status_code == 200:
                logger.info(f"Successfully added gallery image to product description: {product_id}")
                return {
                    'success': True,
                    'fallback_applied': True,
                    'details': 'Image embedded in product description'
                }
            else:
                return {'success': False, 'error': f'Failed to update description: {update_response.status_code}'}
                
        except Exception as e:
            logger.error(f"Enhanced description strategy failed: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _strategy_product_attributes(self, product_id: int, image_bytes: bytes, 
                                         image_title: str) -> Dict[str, Any]:
        """
        Strategy 2: Add image as a product attribute
        
        Creates a custom attribute with image data
        """
        try:
            # Get current product
            product_response = requests.get(
                f"{self.store_url}/wp-json/wc/v3/products/{product_id}",
                auth=(self.consumer_key, self.consumer_secret),
                timeout=30
            )
            
            if product_response.status_code != 200:
                return {'success': False, 'error': f'Failed to get product: {product_response.status_code}'}
            
            product_data = product_response.json()
            current_attributes = product_data.get('attributes', [])
            
            # Create image size info for attribute
            image_size_kb = len(image_bytes) / 1024
            
            # Add artwork info attribute
            artwork_attribute = {
                'id': 0,  # 0 for custom attributes
                'name': 'Original Artwork',
                'position': len(current_attributes),
                'visible': True,
                'variation': False,
                'options': [
                    f"Title: {image_title}",
                    f"Size: {image_size_kb:.1f} KB",
                    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    "View: See product description for full artwork"
                ]
            }
            
            # Add to attributes
            new_attributes = current_attributes + [artwork_attribute]
            
            # Update product
            update_data = {'attributes': new_attributes}
            update_response = requests.put(
                f"{self.store_url}/wp-json/wc/v3/products/{product_id}",
                json=update_data,
                auth=(self.consumer_key, self.consumer_secret),
                timeout=30
            )
            
            if update_response.status_code == 200:
                logger.info(f"Successfully added artwork attribute to product: {product_id}")
                return {
                    'success': True,
                    'fallback_applied': True,
                    'details': 'Image info added as product attribute'
                }
            else:
                return {'success': False, 'error': f'Failed to update attributes: {update_response.status_code}'}
                
        except Exception as e:
            logger.error(f"Product attributes strategy failed: {e}")
            return {'success': False, 'error': str(e)}
    
    async def _strategy_custom_meta(self, product_id: int, image_bytes: bytes, 
                                  image_title: str, alt_text: str) -> Dict[str, Any]:
        """
        Strategy 3: Store image data in custom meta fields
        
        Uses WooCommerce custom meta fields to store image information
        """
        try:
            # Prepare meta data (storing image info, not full base64 due to size limits)
            image_info = {
                'title': image_title,
                'alt_text': alt_text,
                'size_bytes': len(image_bytes),
                'uploaded_at': datetime.now().isoformat(),
                'status': 'Available in product description'
            }
            
            # Update product meta
            update_data = {
                'meta_data': [
                    {
                        'key': '_original_artwork_title',
                        'value': image_title
                    },
                    {
                        'key': '_original_artwork_alt',
                        'value': alt_text
                    },
                    {
                        'key': '_original_artwork_size',
                        'value': str(len(image_bytes))
                    },
                    {
                        'key': '_original_artwork_date',
                        'value': datetime.now().isoformat()
                    },
                    {
                        'key': '_has_original_artwork',
                        'value': 'yes'
                    }
                ]
            }
            
            update_response = requests.put(
                f"{self.store_url}/wp-json/wc/v3/products/{product_id}",
                json=update_data,
                auth=(self.consumer_key, self.consumer_secret),
                timeout=30
            )
            
            if update_response.status_code == 200:
                logger.info(f"Successfully added artwork meta data to product: {product_id}")
                return {
                    'success': True,
                    'fallback_applied': True,
                    'details': 'Image metadata stored in custom fields'
                }
            else:
                return {'success': False, 'error': f'Failed to update meta: {update_response.status_code}'}
                
        except Exception as e:
            logger.error(f"Custom meta strategy failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_available_strategies(self) -> List[str]:
        """Get list of available fallback strategies"""
        return [
            'enhanced_description',
            'product_attributes', 
            'custom_meta'
        ]
    
    async def test_connection(self) -> bool:
        """Test WooCommerce API connection"""
        try:
            response = requests.get(
                f"{self.store_url}/wp-json/wc/v3/products",
                auth=(self.consumer_key, self.consumer_secret),
                params={'per_page': 1},
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False