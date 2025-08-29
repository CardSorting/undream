"""
WooCommerce Service V2 - SOLID Compliant Implementation
Maintains backward compatibility while using new separated architecture
"""
import logging
import asyncio
from typing import Optional, Dict, Any
from .woocommerce.woocommerce_orchestrator import WooCommerceOrchestrator

logger = logging.getLogger(__name__)

class WooCommerceService:
    """
    Backward-compatible WooCommerce service using SOLID architecture
    Delegates to specialized services while maintaining existing interface
    """
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str, 
                 wp_username: Optional[str] = None, wp_password: Optional[str] = None):
        """
        Initialize WooCommerce service with SOLID architecture
        
        Args:
            store_url: WooCommerce store URL
            consumer_key: WooCommerce API consumer key
            consumer_secret: WooCommerce API consumer secret
            wp_username: WordPress username for media uploads (optional)
            wp_password: WordPress application password for media uploads (optional)
        """
        # Initialize the orchestrator with all specialized services
        self.orchestrator = WooCommerceOrchestrator(
            store_url=store_url,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret,
            wp_username=wp_username,
            wp_password=wp_password
        )
        
        # Store configuration for backward compatibility
        self.store_url = store_url
        
        logger.info(f"WooCommerce service V2 initialized for {store_url}")
        logger.info("Using SOLID-compliant architecture with separated services")
        
        # Log service capabilities
        status = self.orchestrator.get_service_status()
        if status['image_upload_capabilities']['wordpress_media_upload']:
            logger.info("WordPress media upload capability enabled")
        else:
            logger.info("WordPress media upload will use fallback method")
        logger.info("Enhanced image metadata generation enabled")
    
    @property
    def wordpress_media_service(self):
        """Expose WordPress media service for unified queue system"""
        return self.orchestrator.image_upload_service.media_service
    
    async def sync_image_as_product(self, image_bytes: bytes, prompt: str, user_name: str, 
                                   user_id: int, aspect_ratio: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Sync generated image to WooCommerce as a product
        Maintains backward compatibility while using new architecture
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: User name
            user_id: User ID
            aspect_ratio: Image aspect ratio (determines product type)
            
        Returns:
            Dictionary with product info or None if failed
        """
        try:
            # Validate input
            is_valid, error_msg = self.orchestrator.validate_image_for_upload(image_bytes)
            if not is_valid:
                logger.error(f"Image validation failed: {error_msg}")
                return None
            
            # Use orchestrator for product creation
            result = await self.orchestrator.sync_image_as_product(
                image_bytes=image_bytes,
                prompt=prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio=aspect_ratio if aspect_ratio is not None else "16:9"
            )
            
            if result:
                logger.info(f"Successfully created product using SOLID architecture: {result['product_name']}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error syncing image to WooCommerce: {e}")
            return None
    
    async def sync_image_as_product_with_type(self, image_bytes: bytes, prompt: str, user_name: str, 
                                            user_id: int, product_type: str) -> Optional[Dict[str, Any]]:
        """
        Sync generated image to WooCommerce with specific product type
        Uses explicit product type instead of determining from aspect ratio
        SUPPORTS ALL PRODUCT TYPES: playmat, shirt, hoodie, mug, phone_case, etc.
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: User name
            user_id: User ID
            product_type: Specific product type (mug, shirt, hoodie, etc.)
            
        Returns:
            Dictionary with product info or None if failed
        """
        try:
            logger.info(f"🛒 WooCommerce sync starting for product_type: '{product_type}' by user: {user_name}")
            
            # Validate input
            is_valid, error_msg = self.orchestrator.validate_image_for_upload(image_bytes)
            if not is_valid:
                logger.error(f"Image validation failed for {product_type}: {error_msg}")
                return None
            
            # Ensure we have a valid product type
            if not product_type or product_type.strip() == "":
                logger.warning(f"Empty product_type provided, defaulting to 'shirt'")
                product_type = "shirt"
            
            logger.info(f"🔄 Processing {product_type} product sync with orchestrator...")
            
            # Use orchestrator with specific product type
            result = await self.orchestrator._sync_product_workflow_with_type(
                image_bytes=image_bytes,
                prompt=prompt,
                user_name=user_name,
                user_id=user_id,
                aspect_ratio="1:1",  # Not used when product_type is specified
                product_type=product_type
            )
            
            if result:
                logger.info(f"✅ Successfully created {product_type} product using SOLID architecture: {result.get('product_name', 'Unknown')}")
            else:
                logger.error(f"❌ Failed to create {product_type} product - orchestrator returned None")
            
            return result
            
        except Exception as e:
            logger.error(f"💥 Error syncing {product_type} image to WooCommerce: {e}")
            import traceback
            logger.error(f"Full traceback: {traceback.format_exc()}")
            return None
    
    def test_connection(self) -> bool:
        """
        Test WooCommerce API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        return self.orchestrator.test_connection()
    
    def get_service_status(self) -> Dict[str, Any]:
        """
        Get comprehensive service status
        
        Returns:
            Dictionary with service status information
        """
        return self.orchestrator.get_service_status()
    
    def get_product_types(self) -> Dict[str, Any]:
        """
        Get available product types and their configurations
        
        Returns:
            Dictionary of product type configurations
        """
        return self.orchestrator.get_product_types()
    
    async def add_gallery_image(self, product_id: int, image_bytes: bytes, 
                               image_title: str, alt_text: str) -> bool:
        """
        Add an image to the gallery of an existing WooCommerce product
        
        Args:
            product_id: WooCommerce product ID
            image_bytes: Image data to add to gallery
            image_title: Title for the image
            alt_text: Alt text for accessibility
            
        Returns:
            True if successful, False otherwise
        """
        try:
            return await self.orchestrator.add_gallery_image_to_product(
                product_id=product_id,
                image_bytes=image_bytes,
                image_title=image_title,
                alt_text=alt_text
            )
        except Exception as e:
            logger.error(f"Error adding gallery image through service wrapper: {e}")
            return False
    
    # Legacy methods for backward compatibility
    def _sync_image_sync(self, image_bytes: bytes, prompt: str, user_name: str, 
                        user_id: int, aspect_ratio: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Legacy synchronous method - now delegates to orchestrator
        Maintained for backward compatibility
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: User name
            user_id: User ID
            aspect_ratio: Image aspect ratio
            
        Returns:
            Dictionary with product info or None if failed
        """
        try:
            # Run async method synchronously for backward compatibility
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(
                    self.sync_image_as_product(image_bytes, prompt, user_name, user_id, aspect_ratio)
                )
                return result
            finally:
                loop.close()
        except Exception as e:
            logger.error(f"Error in legacy sync method: {e}")
            return None
    
    # Additional methods for service introspection
    def get_architecture_info(self) -> Dict[str, Any]:
        """
        Get information about the SOLID architecture implementation
        
        Returns:
            Dictionary with architecture information
        """
        return {
            "architecture": "SOLID Compliant",
            "version": "2.0",
            "design_principles": [
                "Single Responsibility Principle",
                "Open/Closed Principle", 
                "Liskov Substitution Principle",
                "Interface Segregation Principle",
                "Dependency Inversion Principle"
            ],
            "services": {
                "WooCommerceAPIClient": "Handles API communication",
                "ProductFactory": "Creates product data structures",
                "DescriptionGenerator": "Generates rich product descriptions",
                "ImageUploadService": "Manages image uploads",
                "TagGenerator": "Creates product tags",
                "WooCommerceOrchestrator": "Coordinates all services"
            },
            "benefits": [
                "Better testability",
                "Improved maintainability", 
                "Enhanced modularity",
                "Easier debugging",
                "Clear separation of concerns"
            ]
        }
    
    def get_service_metrics(self) -> Dict[str, Any]:
        """
        Get service metrics and statistics
        
        Returns:
            Dictionary with service metrics
        """
        status = self.orchestrator.get_service_status()
        
        return {
            "connection_status": status['api_connection'],
            "upload_capabilities": status['image_upload_capabilities'],
            "available_product_types": len(self.orchestrator.get_product_types()),
            "architecture_version": "2.0 (SOLID Compliant)"
        }
    
    async def test_wordpress_upload(self, image_bytes: bytes) -> Optional[Dict[str, Any]]:
        """
        Test WordPress media upload functionality
        
        Args:
            image_bytes: Test image data
            
        Returns:
            Upload result dictionary or None if failed
        """
        try:
            logger.info("Testing WordPress media upload...")
            
            # Test upload through image upload service
            result = await self.orchestrator.image_upload_service.upload_product_image(
                image_bytes=image_bytes,
                filename="wordpress_auth_test.png",
                alt_text="Testing WordPress authentication",
                title="WordPress Auth Test"
            )
            
            if result.success:
                logger.info(f"WordPress upload test successful: {result.image_data}")
                return {"success": True, "data": result.image_data}
            else:
                logger.error(f"WordPress upload test failed: {result.error}")
                return {"success": False, "error": result.error}
                
        except Exception as e:
            logger.error(f"Error testing WordPress upload: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return None