"""
WooCommerce Orchestrator - Coordinates all WooCommerce services
Follows SOLID principles with dependency injection and single responsibility
"""
import logging
import asyncio
from typing import Optional, Dict, Any, Tuple
from utils.metadata_enhancer import ImageMetadataEnhancer
from .api_client import WooCommerceAPIClient
from .product_factory import ProductFactory
from .description_generator import DescriptionGenerator
from .image_upload_service import ImageUploadService
from .tag_generator import TagGenerator
from .gallery_image_fallback_service import GalleryImageFallbackService
from .image_url_service import ImageURLService
from services.seo.seo_orchestrator import SEOOrchestrator

logger = logging.getLogger(__name__)

class WooCommerceOrchestrator:
    """
    Orchestrates WooCommerce product creation using specialized services
    Follows Single Responsibility Principle - only coordinates service interactions
    Implements Dependency Injection for better testability
    """
    
    def __init__(self, 
                 store_url: str, 
                 consumer_key: str, 
                 consumer_secret: str,
                 wp_username: Optional[str] = None, 
                 wp_password: Optional[str] = None):
        """
        Initialize WooCommerce orchestrator with dependency injection
        
        Args:
            store_url: WooCommerce store URL
            consumer_key: WooCommerce consumer key
            consumer_secret: WooCommerce consumer secret
            wp_username: WordPress username (optional)
            wp_password: WordPress application password (optional)
        """
        self.store_url = store_url
        
        # Log credentials for debugging (without exposing full values)
        logger.info(f"Orchestrator initializing with WP credentials: username={bool(wp_username)}, password={bool(wp_password)}")
        if wp_username:
            logger.info(f"WP Username provided: {wp_username[:10]}...")
        if wp_password:
            logger.info(f"WP Password provided: {wp_password[:10]}...")
        
        # Initialize all specialized services (Dependency Injection)
        self.api_client = WooCommerceAPIClient(store_url, consumer_key, consumer_secret)
        self.product_factory = ProductFactory()
        self.description_generator = DescriptionGenerator()
        self.image_upload_service = ImageUploadService(
            store_url, consumer_key, consumer_secret, wp_username, wp_password
        )
        self.tag_generator = TagGenerator()
        self.metadata_enhancer = ImageMetadataEnhancer()
        self.seo_orchestrator = SEOOrchestrator()
        self.gallery_fallback_service = GalleryImageFallbackService(store_url, consumer_key, consumer_secret)
        self.image_url_service = ImageURLService(store_url, consumer_key, consumer_secret)
        
        logger.info(f"WooCommerce orchestrator initialized for {store_url}")
        
        # Log service capabilities
        capabilities = self.image_upload_service.get_upload_capabilities()
        logger.info(f"Image upload capabilities: {capabilities}")
    
    async def sync_image_as_product(self, 
                                   image_bytes: bytes, 
                                   prompt: str, 
                                   user_name: str, 
                                   user_id: int, 
                                   aspect_ratio: str = "16:9") -> Optional[Dict[str, Any]]:
        """
        Main orchestration method - creates WooCommerce product from image
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio
            
        Returns:
            Product information dictionary or None if failed
        """
        try:
            # Call async method directly - no longer needs executor since we fixed the blocking issue
            result = await self._sync_product_workflow(
                image_bytes, prompt, user_name, user_id, aspect_ratio
            )
            return result
        except Exception as e:
            logger.error(f"Error in sync workflow: {e}")
            return None


    
    async def _sync_product_workflow(self, 
                                    image_bytes: bytes, 
                                    prompt: str, 
                                    user_name: str, 
                                    user_id: int, 
                                    aspect_ratio: str) -> Optional[Dict[str, Any]]:
        """
        Synchronous product creation workflow orchestration
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio
            
        Returns:
            Product information dictionary or None if failed
        """
        try:
            # Step 1: Determine product type and generate enhanced metadata
            product_type = self.product_factory.determine_product_type(aspect_ratio)
            
            # Add detailed logging for metadata generation
            logger.info(f"Generating metadata with: prompt='{prompt}', user_name='{user_name}', product_type='{product_type}', aspect_ratio='{aspect_ratio}'")
            
            enhanced_metadata = self.metadata_enhancer.generate_image_metadata(
                prompt=prompt,
                user_name=user_name,
                product_type=product_type,
                aspect_ratio=aspect_ratio
            )
            
            logger.info(f"Metadata generation result: type={type(enhanced_metadata)}, is_dict={isinstance(enhanced_metadata, dict)}, is_none={enhanced_metadata is None}")
            
            # Defensive check for metadata
            if not enhanced_metadata or not isinstance(enhanced_metadata, dict):
                logger.error(f"Metadata enhancer returned invalid data: {type(enhanced_metadata)}, value={enhanced_metadata}")
                enhanced_metadata = {
                    'title': f"Custom {product_type.title()} Artwork",
                    'description': prompt,
                    'alt_text': f"Custom {product_type} artwork",
                    'creator': user_name,
                    'creation_date': '2025-06-26T00:00:00',
                    'product_type': product_type,
                    'aspect_ratio': aspect_ratio
                }
                logger.info(f"Using fallback metadata with title: {enhanced_metadata['title']}")
            else:
                logger.info(f"Metadata generation successful: {len(enhanced_metadata)} fields, title='{enhanced_metadata.get('title', 'NO TITLE')}')")
            
            logger.info(f"Processing {product_type} product with enhanced metadata")
            
            # Step 2: Generate enhanced alt text
            enhanced_alt_text = self.metadata_enhancer.generate_enhanced_alt_text(
                prompt=prompt,
                product_type=product_type,
                aspect_ratio=aspect_ratio,
                user_name=user_name
            )
            
            # Step 3: Generate filename for image upload (SKU will be generated during product creation)
            # Use a temporary filename for upload, actual SKU will be assigned in product data
            temp_filename = f"{product_type}_{user_name}_{len(user_name)}.png"
            filename = temp_filename
            
            # Get title safely from metadata with defensive programming
            if enhanced_metadata and isinstance(enhanced_metadata, dict):
                image_title = enhanced_metadata.get('title', f"Custom {product_type} artwork")
            else:
                image_title = f"Custom {product_type} artwork"
                logger.warning(f"Enhanced metadata is None or invalid type, using fallback title: {image_title}")
            
            # Queue image upload with collision prevention
            upload_job_id = await self.image_upload_service.upload_product_image_async(
                image_bytes=image_bytes,
                filename=filename,
                alt_text=enhanced_alt_text,
                title=image_title,
                user_id=user_id,
                user_name=user_name,
                upload_type="product"
            )
            
            # For immediate product creation, fall back to base64 embedding
            # The queued upload will complete in the background
            upload_result = await self.image_upload_service.upload_product_image(
                image_bytes=image_bytes,
                filename=filename,
                alt_text=enhanced_alt_text,
                title=image_title
            )
            
            logger.info(f"Queued WordPress upload: {upload_job_id}, using fallback for immediate product creation")
            
            # Step 4: Generate product description (with or without embedded image)
            try:
                logger.info(f"Generating description for {product_type}")
                description = self.description_generator.generate_description(
                    product_type=product_type,
                    prompt=prompt,
                    user_name=user_name,
                    enhanced_metadata=enhanced_metadata,
                    image_base64=upload_result.fallback_base64 if not upload_result.success else None
                )
                logger.info(f"Description generated: {len(description)} chars")
            except Exception as e:
                logger.error(f"Error generating description: {e}")
                raise
            
            # Step 5: Generate product tags
            try:
                logger.info(f"Generating tags for {product_type}")
                tags = self.tag_generator.generate_product_tags(enhanced_metadata, user_name)
                validated_tags = self.tag_generator.validate_tags(tags)
                logger.info(f"Tags generated: {len(validated_tags)} tags")
            except Exception as e:
                logger.error(f"Error generating tags: {e}")
                raise
            
            # Step 6: Create product data structure with detailed error tracking
            logger.info(f"Creating product data for {product_type} with enhanced_metadata type: {type(enhanced_metadata)}")
            logger.info(f"Enhanced metadata keys: {list(enhanced_metadata.keys()) if enhanced_metadata else 'None'}")
            
            try:
                product_data = self.product_factory.create_product_data(
                    product_type=product_type,
                    prompt=prompt,
                    user_name=user_name,
                    user_id=user_id,
                    description=description,
                    tags=validated_tags,
                    images_data=upload_result.image_data if upload_result.success else [],
                    enhanced_metadata=enhanced_metadata
                )
                logger.info(f"Product data created successfully: {len(product_data)} fields")
            except Exception as e:
                logger.error(f"Error creating product data: {e}")
                logger.error(f"Error type: {type(e)}")
                logger.error(f"Product type: {product_type}")
                logger.error(f"Enhanced metadata: {enhanced_metadata}")
                raise
            
            # Step 7: Create product via API
            success, product_info, error = self.api_client.create_product(product_data)
            
            if success and product_info:
                logger.info(f"Successfully orchestrated product creation: {product_info['product_name']}")
                
                # Add orchestration metadata
                product_info.update({
                    "enhanced_metadata": enhanced_metadata,
                    "image_upload_success": upload_result.success,
                    "tags_count": len(validated_tags),
                    "product_type": product_type
                })
                
                return product_info
            else:
                logger.error(f"Product creation failed: {error}")
                return None
                
        except Exception as e:
            logger.error(f"Error in product workflow: {e}")
            return None
    
    async def _sync_product_workflow_with_type(self, 
                                              image_bytes: bytes, 
                                              prompt: str, 
                                              user_name: str, 
                                              user_id: int, 
                                              aspect_ratio: str,
                                              product_type: str) -> Optional[Dict[str, Any]]:
        """
        Synchronous product creation workflow orchestration with specific product type
        
        Args:
            image_bytes: Generated image data
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            aspect_ratio: Image aspect ratio
            product_type: Specific product type (mug, shirt, hoodie, etc.)
            
        Returns:
            Product information dictionary or None if failed
        """
        try:
            # Step 1: Use the specified product type instead of determining from aspect ratio
            logger.info(f"Creating {product_type} product for user {user_name}")
            
            # Add detailed logging for metadata generation
            logger.info(f"Generating metadata with: prompt='{prompt}', user_name='{user_name}', product_type='{product_type}', aspect_ratio='{aspect_ratio}'")
            
            enhanced_metadata = self.metadata_enhancer.generate_image_metadata(
                prompt=prompt,
                user_name=user_name,
                product_type=product_type,
                aspect_ratio=aspect_ratio
            )
            
            logger.info(f"Metadata generation result: type={type(enhanced_metadata)}, is_dict={isinstance(enhanced_metadata, dict)}, is_none={enhanced_metadata is None}")
            
            # Defensive check for metadata
            if not enhanced_metadata or not isinstance(enhanced_metadata, dict):
                logger.error(f"Metadata enhancer returned invalid data: {type(enhanced_metadata)}, value={enhanced_metadata}")
                enhanced_metadata = {
                    'title': f"Custom {product_type.title()} Artwork",
                    'description': prompt,
                    'alt_text': f"Custom {product_type} artwork",
                    'creator': user_name,
                    'creation_date': '2025-06-26T00:00:00',
                    'product_type': product_type,
                    'aspect_ratio': aspect_ratio
                }
                logger.info(f"Using fallback metadata with title: {enhanced_metadata['title']}")
            else:
                logger.info(f"Metadata generation successful: {len(enhanced_metadata)} fields, title='{enhanced_metadata.get('title', 'NO TITLE')}')")
            
            logger.info(f"Processing {product_type} product with enhanced metadata")
            
            # Step 2: Generate enhanced alt text
            enhanced_alt_text = self.metadata_enhancer.generate_enhanced_alt_text(
                prompt=prompt,
                product_type=product_type,
                aspect_ratio=aspect_ratio,
                user_name=user_name
            )
            
            # Step 3: Generate filename for image upload (SKU will be generated during product creation)
            filename = f"custom_{product_type}_{user_name}_{aspect_ratio.replace(':', 'x')}.png"
            
            # Step 4: Upload image to WordPress media library
            upload_result = await self.image_upload_service.upload_product_image(
                image_bytes=image_bytes,
                filename=filename,
                alt_text=enhanced_alt_text,
                title=enhanced_metadata.get('title', f'Custom {product_type.title()} Design')
            )
            
            # Step 5: Generate enhanced product description
            description = self.description_generator.generate_description(
                product_type=product_type,
                prompt=prompt,
                user_name=user_name,
                enhanced_metadata=enhanced_metadata,
                image_base64=upload_result.fallback_base64 if upload_result else None
            )
            
            # Step 6: Generate product tags
            tags = self.tag_generator.generate_product_tags(
                enhanced_metadata=enhanced_metadata,
                user_name=user_name
            )
            
            # Validate tags
            validated_tags = self.tag_generator.validate_tags(tags)
            
            # Step 7: Create product data structure with detailed error tracking
            logger.info(f"Creating product data for {product_type} with enhanced_metadata type: {type(enhanced_metadata)}")
            logger.info(f"Enhanced metadata keys: {list(enhanced_metadata.keys()) if enhanced_metadata else 'None'}")
            
            try:
                product_data = self.product_factory.create_product_data(
                    product_type=product_type,
                    prompt=prompt,
                    user_name=user_name,
                    user_id=user_id,
                    description=description,
                    tags=validated_tags,
                    images_data=upload_result.image_data if upload_result.success else [],
                    enhanced_metadata=enhanced_metadata
                )
                logger.info(f"Product data created successfully: {len(product_data)} fields")
            except Exception as e:
                logger.error(f"Error creating product data: {e}")
                logger.error(f"Error type: {type(e)}")
                logger.error(f"Product type: {product_type}")
                logger.error(f"Enhanced metadata: {enhanced_metadata}")
                raise
            
            # Step 8: Create product via API
            success, product_info, error = self.api_client.create_product(product_data)
            
            if success and product_info:
                logger.info(f"Successfully created {product_type} product: {product_info.get('name', 'Unknown')}")
                return product_info
            else:
                logger.error(f"Product creation failed: {error}")
                return None
                
        except Exception as e:
            logger.error(f"Error in product workflow with type {product_type}: {e}")
            return None
    
    def test_connection(self) -> bool:
        """
        Test WooCommerce connection
        
        Returns:
            True if connection successful
        """
        return self.api_client.test_connection()
    
    def get_service_status(self) -> Dict[str, Any]:
        """
        Get comprehensive service status
        
        Returns:
            Dictionary with service status information
        """
        capabilities = self.image_upload_service.get_upload_capabilities()
        store_info = self.api_client.get_store_info()
        
        return {
            "store_url": self.store_url,
            "api_connection": self.test_connection(),
            "image_upload_capabilities": capabilities,
            "store_info": store_info,
            "services": {
                "api_client": "initialized",
                "product_factory": "initialized",
                "description_generator": "initialized",
                "image_upload_service": "initialized",
                "tag_generator": "initialized",
                "metadata_enhancer": "initialized"
            }
        }
    
    def get_product_types(self) -> Dict[str, Any]:
        """
        Get available product types and their configurations
        
        Returns:
            Dictionary of product type configurations
        """
        return self.product_factory.get_product_types_info()
    
    def validate_image_for_upload(self, image_bytes: bytes) -> Tuple[bool, Optional[str]]:
        """
        Validate image data before processing
        
        Args:
            image_bytes: Image data to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        return self.image_upload_service.validate_image_data(image_bytes)
    
    # Service injection methods for testing (Dependency Injection support)
    def inject_api_client(self, api_client: WooCommerceAPIClient):
        """Inject custom API client for testing"""
        self.api_client = api_client
    
    def inject_product_factory(self, product_factory: ProductFactory):
        """Inject custom product factory for testing"""
        self.product_factory = product_factory
    
    def inject_description_generator(self, description_generator: DescriptionGenerator):
        """Inject custom description generator for testing"""
        self.description_generator = description_generator
    
    def inject_image_upload_service(self, image_upload_service: ImageUploadService):
        """Inject custom image upload service for testing"""
        self.image_upload_service = image_upload_service
    
    def inject_tag_generator(self, tag_generator: TagGenerator):
        """Inject custom tag generator for testing"""
        self.tag_generator = tag_generator
    
    def inject_metadata_enhancer(self, metadata_enhancer: ImageMetadataEnhancer):
        """Inject custom metadata enhancer for testing"""
        self.metadata_enhancer = metadata_enhancer
    
    async def add_gallery_image_to_product(self, product_id: int, image_bytes: bytes, 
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
            logger.info(f"Adding gallery image to product {product_id}")
            
            # Step 1: Upload image to WordPress media library
            filename = f"gallery_{product_id}_{len(image_bytes)}.png"
            upload_result = await self.image_upload_service.upload_product_image(
                image_bytes=image_bytes,
                filename=filename,
                alt_text=alt_text,
                title=image_title
            )
            
            # Step 2: Get current product data
            success, current_product, error = self.api_client.get_product(product_id)
            if not success:
                logger.error(f"Failed to get product {product_id}: {error}")
                return False
            
            # Step 3: Prepare gallery images list
            gallery_images = current_product.get('images', []) if current_product else []
            
            # Step 4: Add new image to gallery
            if upload_result and upload_result.success and upload_result.image_data:
                # Use WordPress media library image
                if isinstance(upload_result.image_data, list) and len(upload_result.image_data) > 0:
                    new_image = upload_result.image_data[0]
                else:
                    new_image = upload_result.image_data
                
                if isinstance(new_image, dict):
                    gallery_images.append({
                        'id': new_image.get('id'),
                        'src': new_image.get('src'),
                        'name': image_title,
                        'alt': alt_text
                    })
                    logger.info(f"Added WordPress media image to gallery: {new_image.get('src')}")
                else:
                    logger.warning(f"Unexpected image data type: {type(new_image)}")
            else:
                # WordPress media upload failed - try proper URL creation first
                logger.info("WordPress media upload failed, creating accessible image URL...")
                gallery_image = await self.image_url_service.create_woocommerce_gallery_image(
                    image_bytes, filename, alt_text, image_title
                )
                
                if gallery_image:
                    # Successfully created accessible URL - add to gallery
                    gallery_images.append(gallery_image)
                    logger.info(f"Added gallery image with accessible URL: {gallery_image.get('src', '')[:50]}...")
                else:
                    # URL creation failed - use fallback strategies  
                    logger.info("URL creation failed, attempting fallback strategies...")
                    fallback_result = await self.gallery_fallback_service.add_gallery_image_with_fallbacks(
                        product_id, image_bytes, image_title, alt_text
                    )
                    
                    if fallback_result['success']:
                        logger.info(f"Gallery image added using fallback method: {fallback_result['method_used']}")
                        return True
                    else:
                        logger.warning(f"All gallery image strategies failed: {fallback_result.get('error', 'Unknown error')}")
                        return False
            
            # Step 5: Update product with new gallery images
            update_data = {
                'images': gallery_images
            }
            
            success, updated_product, error = self.api_client.update_product(product_id, update_data)
            if success:
                logger.info(f"Successfully added gallery image to product {product_id}")
                return True
            else:
                logger.error(f"Failed to update product {product_id} with gallery image: {error}")
                return False
                
        except Exception as e:
            logger.error(f"Error adding gallery image to product {product_id}: {e}")
            return False