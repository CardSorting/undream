"""
Job Processors for Unified Job Queue System
Contains all the processing logic for different job types
"""

import asyncio
import logging
from typing import Dict, Any, Optional
import time

logger = logging.getLogger(__name__)


class JobProcessors:
    """Collection of job processors for the unified queue"""
    
    def __init__(self):
        self._image_service = None
        self._woocommerce_service = None
        self._editing_service = None
        self._seo_service = None
        self._wordpress_media_service = None
    
    def configure_services(self, 
                          image_service=None,
                          woocommerce_service=None, 
                          editing_service=None,
                          seo_service=None,
                          wordpress_media_service=None):
        """Configure services for processors"""
        self._image_service = image_service
        self._woocommerce_service = woocommerce_service
        self._editing_service = editing_service
        self._seo_service = seo_service
        self._wordpress_media_service = wordpress_media_service
        logger.info("Job processors configured with services")
    
    async def process_image_generation(self, input_data: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Process image generation job"""
        logger.info("Processing image generation job")
        
        if not self._image_service:
            raise ValueError("Image service not configured")
        
        # Extract input data
        user_id = input_data['user_id']
        channel_id = input_data.get('channel_id')
        prompt = input_data['prompt']
        user_name = input_data['user_name']
        aspect_ratio = input_data.get('aspect_ratio', '1:1')
        
        try:
            # Generate image using existing service
            image_bytes, gen_metadata, is_edit = await self._image_service.create_new_image(
                user_id, channel_id, prompt, user_name, aspect_ratio
            )
            
            if not image_bytes:
                error_msg = "Failed to generate image"
                if gen_metadata and 'error' in gen_metadata:
                    error_msg = gen_metadata.get('message', error_msg)
                raise ValueError(error_msg)
            
            return {
                'success': True,
                'image_bytes': image_bytes,
                'metadata': gen_metadata,
                'is_edit': is_edit,
                'aspect_ratio': aspect_ratio
            }
            
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def process_image_editing(self, input_data: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Process image editing job"""
        logger.info("Processing image editing job")
        
        if not self._image_service:
            raise ValueError("Image service not configured")
        
        # Extract input data
        user_id = input_data['user_id']
        channel_id = input_data.get('channel_id')
        prompt = input_data['prompt']
        processed_images = input_data['processed_images']
        mask_file_id = input_data.get('mask_file_id')
        
        try:
            # Edit image using existing service
            image_bytes, edit_metadata, _ = await self._image_service.edit_image_with_reference(
                user_id, channel_id, prompt, processed_images, mask_file_id
            )
            
            if not image_bytes:
                raise ValueError("Failed to edit image")
            
            return {
                'success': True,
                'image_bytes': image_bytes,
                'metadata': edit_metadata
            }
            
        except Exception as e:
            logger.error(f"Image editing failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def process_mockup_creation(self, input_data: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Process mockup creation job"""
        logger.info("Processing mockup creation job")
        
        if not self._editing_service:
            raise ValueError("Editing service not configured")
        
        # Extract input data
        base_image_bytes = input_data['base_image_bytes']
        product_category = input_data['product_category']
        user_prompt = input_data.get('user_prompt', '')
        user_id = input_data['user_id']
        user_name = input_data['user_name']
        aspect_ratio = input_data.get('aspect_ratio', '1:1')
        
        # Debug logging for prompt issue
        logger.info(f"Mockup creation - user_prompt: '{user_prompt}' (len: {len(user_prompt) if user_prompt else 0})")
        logger.info(f"Input data keys: {list(input_data.keys())}")
        
        try:
            # Use a simplified mockup approach without the complex queue system
            # This is a temporary solution until the mockup system is fully migrated
            result = await self._create_simple_mockup(
                image_bytes=base_image_bytes,
                product_category=product_category,
                user_prompt=user_prompt,
                user_id=user_id,
                user_name=user_name,
                aspect_ratio=aspect_ratio,
    
            )
            
            return {
                'success': result.get('success', False) if result else False,
                'image_bytes': result.get('image_bytes') if result else None,
                'mockup_result': result,
                'product_category': product_category
            }
            
        except Exception as e:
            logger.error(f"Mockup creation failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'image_bytes': None,
                'mockup_result': None,
                'product_category': product_category
            }
    
    async def _create_simple_mockup(self, image_bytes, product_category, user_prompt, user_id, user_name, aspect_ratio):
        """Simplified mockup creation using direct executor approach"""
        logger.info(f"Creating {product_category} mockup for user {user_name}")
        
        try:
            # Import required components directly without queue dependency
            from .mockup.models import MockupCategory, AspectRatio, MockupConfiguration
            from .mockup.core import MockupExecutor
            from .mockup.registry import MockupRegistry
            from .mockup.validators import MockupValidator
            
            # Create basic components
            registry = MockupRegistry()
            validator = MockupValidator()
            executor = MockupExecutor(registry, validator)
            
            # Register generators
            await self._register_mockup_generators(registry)
            
            # Convert category to enum
            try:
                category_enum = MockupCategory(product_category.lower())
            except ValueError:
                logger.warning(f"Unsupported product category: {product_category}, using general")
                category_enum = MockupCategory.GENERAL
            
            # Convert aspect ratio to enum
            try:
                aspect_ratio_enum = AspectRatio(aspect_ratio)
            except ValueError:
                # Use category-specific default aspect ratios
                category_defaults = {
                    MockupCategory.PLAYMAT: AspectRatio.RATIO_16_9,
                    MockupCategory.BUSINESS_CARD: AspectRatio.RATIO_16_9,
                    MockupCategory.POSTER: AspectRatio.RATIO_16_9,
                    MockupCategory.ATC: AspectRatio.RATIO_9_16,
                }
                default_ratio = category_defaults.get(category_enum, AspectRatio.RATIO_1_1)
                logger.warning(f"Unsupported aspect ratio {aspect_ratio}, using {default_ratio.value} for category {category_enum.value}")
                aspect_ratio_enum = default_ratio
            
            # Create context for mockup generation
            context = self._create_mockup_context(
                image_bytes, user_prompt, user_id, user_name, 
                aspect_ratio_enum, category_enum
            )
            
            # Execute mockup generation directly
            result = await executor.execute_mockup(self._create_mockup_job(context))
            
            # If mockup was successful, trigger follow-up jobs
            if result.success and result.image_bytes:
                enhanced_metadata = result.metadata.copy() if result.metadata else {}
                
                await self._trigger_post_mockup_jobs(
                    mockup_image_bytes=result.image_bytes,
                    original_image_bytes=image_bytes,
                    user_id=user_id,
                    user_name=user_name,
                    product_category=product_category,
                    user_prompt=user_prompt,
                    metadata=enhanced_metadata,
                    generator_id=result.generator_id
                )
            
            return {
                'success': result.success,
                'image_bytes': result.image_bytes,
                'message': f'{product_category} mockup created successfully' if result.success else result.error_message,
                'product_category': product_category,
                'user_prompt': user_prompt,
                'metadata': result.metadata,
                'generator_id': result.generator_id
            }
            
        except Exception as e:
            logger.error(f"Mockup creation failed: {e}")
            return {
                'success': False,
                'image_bytes': None,
                'message': f'Failed to create {product_category} mockup: {str(e)}',
                'product_category': product_category,
                'user_prompt': user_prompt
            }
    
    async def _register_mockup_generators(self, registry):
        """Register mockup generators with the registry"""
        try:
            # Import and register core generators
            from .mockup.generators.general_generator import GeneralProductGenerator
            
            # Register general generator as fallback
            general_gen = GeneralProductGenerator(self._editing_service)
            registry.register_generator(general_gen)
            logger.info("Registered general mockup generator")
            
            # Try to register specific generators
            try:
                from .mockup.generators.apparel_generators import ShirtMockupGenerator, HoodieMockupGenerator, SweatshirtMockupGenerator
                from .mockup.generators.accessory_generators import (
                    PhoneCaseMockupGenerator, MugMockupGenerator, PinbackButtonGenerator,
                    NotebookMockupGenerator, MagnetMockupGenerator, CoastersMockupGenerator, ToteBagMockupGenerator
                )
                from .mockup.generators.playmat_generators import PlaymatProductShowcaseGenerator, PlaymatLifestyleGenerator
                from .mockup.generators.print_generators import (
                    PosterFramedGenerator, CanvasGalleryGenerator, BusinessCardMockupGenerator,
                    InstantFilmMockupGenerator, ATCProductDisplayGenerator, ATCCollectionGenerator,
                    PosterMockupGenerator
                )
                
                generators = [
                    # Apparel generators
                    ShirtMockupGenerator(self._editing_service),
                    HoodieMockupGenerator(self._editing_service),
                    SweatshirtMockupGenerator(self._editing_service),
                    # Accessory generators
                    PhoneCaseMockupGenerator(self._editing_service),
                    MugMockupGenerator(self._editing_service),
                    PinbackButtonGenerator(self._editing_service),
                    NotebookMockupGenerator(self._editing_service),
                    MagnetMockupGenerator(self._editing_service),
                    CoastersMockupGenerator(self._editing_service),
                    ToteBagMockupGenerator(self._editing_service),
                    # Playmat generators
                    PlaymatProductShowcaseGenerator(self._editing_service),
                    PlaymatLifestyleGenerator(self._editing_service),
                    # Print generators
                    PosterFramedGenerator(self._editing_service),
                    CanvasGalleryGenerator(self._editing_service),
                    BusinessCardMockupGenerator(self._editing_service),
                    InstantFilmMockupGenerator(self._editing_service),
                    ATCProductDisplayGenerator(self._editing_service),
                    ATCCollectionGenerator(self._editing_service),
                    PosterMockupGenerator(self._editing_service)
                ]
                
                for gen in generators:
                    registry.register_generator(gen)
                    logger.info(f"Registered {gen.get_generator_id()}")
                    
            except ImportError as ie:
                logger.warning(f"Could not import specific generators: {ie}")
                
        except Exception as e:
            logger.error(f"Failed to register generators: {e}")
    
    def _create_mockup_context(self, image_bytes, prompt, user_id, user_name, aspect_ratio, category):
        """Create a mockup context object"""
        class MockupContext:
            def __init__(self, image_bytes, prompt, user_id, user_name, aspect_ratio, category):
                self._base_image_bytes = image_bytes
                self._original_prompt = prompt
                self._user_id = user_id
                self._user_name = user_name
                self._aspect_ratio = aspect_ratio
                self._category = category
                self._metadata = {}
            
            @property
            def base_image_bytes(self):
                return self._base_image_bytes
            
            @property
            def original_prompt(self):
                return self._original_prompt
            
            @property
            def aspect_ratio(self):
                return self._aspect_ratio
            
            @property
            def category(self):
                return self._category
            
            @property
            def metadata(self):
                return self._metadata
            
            @property
            def user_info(self):
                return type('UserInfo', (), {
                    'user_id': self._user_id,
                    'user_name': self._user_name
                })()
        
        return MockupContext(image_bytes, prompt, user_id, user_name, aspect_ratio, category)
    
    def _create_mockup_job(self, context):
        """Create a mockup job from context"""
        from .mockup.models import MockupJob
        return MockupJob.create(context)
    
    async def process_sticker_creation(self, input_data: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Process sticker creation job"""
        logger.info("Processing sticker creation job")
        
        # Extract input data
        prompt = input_data['prompt']
        user_name = input_data['user_name']
        
        try:
            import replicate
            import aiohttp
            
            # Run the sticker maker model
            output = replicate.run(
                "fofr/sticker-maker:4acb778eb059772225ec213948f0660867b2e03f277448f18cf1800b96a65a1a",
                input={
                    "steps": 17,
                    "width": 1152,
                    "height": 1152,
                    "prompt": prompt,
                    "output_format": "webp",
                    "output_quality": 100,
                    "negative_prompt": "",
                    "number_of_images": 1
                }
            )
            
            if not output or len(output) == 0:
                raise ValueError("Sticker generation returned no results")
            
            # Download the generated sticker
            sticker_url = output[0].url()
            async with aiohttp.ClientSession() as session:
                async with session.get(sticker_url) as response:
                    if response.status != 200:
                        raise ValueError(f"Failed to download sticker: HTTP {response.status}")
                    
                    sticker_data = await response.read()
            
            return {
                'success': True,
                'image_bytes': sticker_data,
                'format': 'webp',
                'prompt': prompt
            }
            
        except Exception as e:
            logger.error(f"Sticker creation failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def process_wordpress_upload(self, input_data: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Process WordPress media upload job"""
        logger.info("Processing WordPress upload job")
        
        if not self._wordpress_media_service:
            raise ValueError("WordPress media service not configured")
        
        # Extract input data - handle both regular uploads and mockup uploads
        image_bytes = input_data.get('image_bytes') or input_data.get('mockup_image_bytes')
        if not image_bytes:
            logger.error(f"WordPress upload failed - missing image data. Available keys: {list(input_data.keys())}")
            raise ValueError("No image_bytes or mockup_image_bytes found in input_data")
        
        # Generate filename if not provided
        filename = input_data.get('filename')
        if not filename:
            # Generate filename from product category or use default
            product_category = input_data.get('product_category', 'product')
            filename = f"{product_category}_mockup.png"
        
        logger.info(f"WordPress upload - image_bytes size: {len(image_bytes)}, filename: {filename}, product_category: {input_data.get('product_category')}")
        
        alt_text = input_data.get('alt_text')
        title = input_data.get('title')
        
        try:
            # Upload to WordPress
            result = await self._wordpress_media_service.upload_image(
                image_bytes, filename, alt_text, title
            )
            
            if not result:
                raise ValueError("WordPress upload returned no result")
            
            return {
                'success': True,
                'wordpress_id': result.get('id'),
                'wordpress_url': result.get('source_url'),
                'result': result
            }
            
        except Exception as e:
            logger.error(f"WordPress upload failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def process_woocommerce_sync(self, input_data: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Process WooCommerce product sync job with enhanced product categorization"""
        logger.info("Processing WooCommerce sync job")
        
        if not self._woocommerce_service:
            raise ValueError("WooCommerce service not configured")
        
        # Extract input data - handle both regular sync and mockup sync formats
        image_bytes = input_data.get('image_bytes') or input_data.get('mockup_image_bytes')
        prompt = input_data.get('prompt') or input_data.get('user_prompt', '')
        user_name = input_data['user_name']
        user_id = input_data['user_id']
        product_type = input_data.get('product_type') or input_data.get('product_category')
        aspect_ratio = input_data.get('aspect_ratio')
        
        # Debug logging for WooCommerce sync data
        logger.info(f"WooCommerce sync - image_bytes: {len(image_bytes) if image_bytes else 'None'}, prompt: '{prompt}', product_type: '{product_type}'")
        logger.info(f"WooCommerce sync input_data keys: {list(input_data.keys())}")
        
        try:
            # Use product category mapping if no explicit product type
            if not product_type and aspect_ratio:
                from .woocommerce.product_category_mapping_service import ProductCategoryMappingService
                mapping_service = ProductCategoryMappingService()
                product_type = mapping_service.get_primary_category_for_ratio(aspect_ratio)
            
            # Default to shirt if still no product type
            if not product_type:
                product_type = 'shirt'
            
            logger.info(f"Syncing as {product_type} product (aspect_ratio: {aspect_ratio})")
            
            # Ensure WooCommerce sync happens for ALL product types, not just playmats
            logger.info(f"Starting WooCommerce sync for product_type: '{product_type}' (user: {user_name})")
            
            # Sync as WooCommerce product with proper categorization
            result = await self._woocommerce_service.sync_image_as_product_with_type(
                image_bytes=image_bytes,
                prompt=prompt,
                user_name=user_name,
                user_id=user_id,
                product_type=product_type
            )
            
            if result:
                logger.info(f"✅ Successfully synced {product_type} product to WooCommerce: {result.get('product_name', 'Unknown')}")
            else:
                logger.warning(f"❌ Failed to sync {product_type} product to WooCommerce")
            
            if not result:
                raise ValueError("WooCommerce sync returned no result")
            
            # Enhanced result with product categorization info
            return {
                'success': True,
                'product_id': result.get('product_id'),
                'product_name': result.get('product_name'),
                'product_url': result.get('product_url'),
                'product_type': product_type,
                'aspect_ratio': aspect_ratio,
                'result': result,
                'sync_metadata': {
                    'processing_time': metadata.get('processing_time', 0),
                    'complexity_score': self._calculate_sync_complexity(image_bytes, prompt, product_type),
                    'estimated_duration': self._estimate_sync_duration(image_bytes, prompt, product_type)
                }
            }
            
        except Exception as e:
            logger.error(f"WooCommerce sync failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'product_type': product_type,
                'aspect_ratio': aspect_ratio
            }
    
    def _calculate_sync_complexity(self, image_bytes: bytes, prompt: str, product_type: str) -> int:
        """Calculate WooCommerce sync complexity (matches sync_queue logic)"""
        complexity = 1
        
        # Image size factor
        if len(image_bytes) > 5 * 1024 * 1024:  # > 5MB
            complexity += 2
        elif len(image_bytes) > 2 * 1024 * 1024:  # > 2MB
            complexity += 1
        
        # Product type complexity
        complex_types = ['playmat', 'poster', 'canvas']
        if product_type and any(ct in product_type.lower() for ct in complex_types):
            complexity += 1
        
        # Prompt length (affects metadata generation)
        if len(prompt) > 200:
            complexity += 1
            
        return min(complexity, 5)  # Cap at 5
    
    def _estimate_sync_duration(self, image_bytes: bytes, prompt: str, product_type: str) -> float:
        """Estimate sync processing duration (matches sync_queue logic)"""
        base_duration = 20.0  # Base 20 seconds
        complexity_score = self._calculate_sync_complexity(image_bytes, prompt, product_type)
        complexity_multiplier = {1: 1.0, 2: 1.3, 3: 1.6, 4: 2.0, 5: 2.5}
        return base_duration * complexity_multiplier.get(complexity_score, 1.0)
    
    async def process_seo_optimization(self, input_data: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Process SEO optimization job"""
        logger.info("Processing SEO optimization job")
        
        if not self._seo_service:
            raise ValueError("SEO service not configured")
        
        # Extract input data
        product_type = input_data['product_type']
        original_prompt = input_data['original_prompt']
        enhanced_metadata = input_data.get('enhanced_metadata')
        price = input_data.get('price', '0.00')
        
        try:
            # Run SEO optimization synchronously
            result = self._seo_service.optimize_product_seo(
                product_type=product_type,
                original_prompt=original_prompt,
                enhanced_metadata=enhanced_metadata,
                price=price
            )
            
            return {
                'success': True,
                'seo_result': result,
                'optimized_title': result.get('optimized_title', ''),
                'optimized_description': result.get('optimized_description', ''),
                'keywords': result.get('keywords', [])
            }
            
        except Exception as e:
            logger.error(f"SEO optimization failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    async def _trigger_post_mockup_jobs(self, mockup_image_bytes: bytes, original_image_bytes: bytes,
                                       user_id: int, user_name: str, product_category: str,
                                       user_prompt: str, metadata: dict, generator_id: str):
        """
        Trigger follow-up jobs after successful mockup completion:
                    1. Mockup image generation
        2. WooCommerce sync with both original and mockup images  
        3. WordPress upload
        """
        try:
            logger.info(f"Triggering post-mockup jobs for {product_category} mockup by {user_name}")
            
            # Get the unified queue to submit follow-up jobs
            from .unified_job_queue import get_unified_queue
            queue = await get_unified_queue()
            

            
            # 2. Queue WooCommerce sync job with both images for ALL product types
            from .unified_job_queue import JobType, JobPriority
            
            logger.info(f"🛒 Queueing WooCommerce sync for product type: {product_category} (all product types supported)")
            
            woocommerce_job_id = await queue.submit_job(
                job_type=JobType.WOOCOMMERCE_SYNC,
                user_id=user_id,
                user_name=user_name,
                input_data={
                    'mockup_image_bytes': mockup_image_bytes,
                    'original_image_bytes': original_image_bytes,
                    'product_category': product_category,
                    'user_prompt': user_prompt,
                    'generator_id': generator_id,
                    'user_name': user_name,
                    'user_id': user_id
                },
                metadata=metadata,
                priority=JobPriority.NORMAL
            )
            
            logger.info(f"✅ Queued WooCommerce sync job {woocommerce_job_id} for {product_category}")
            
            # 3. Queue WordPress upload job (depends on WooCommerce sync)
            wordpress_job_id = await queue.submit_job(
                job_type=JobType.WORDPRESS_UPLOAD,
                user_id=user_id,
                user_name=user_name,
                input_data={
                    'mockup_image_bytes': mockup_image_bytes,
                    'original_image_bytes': original_image_bytes,
                    'product_category': product_category,
                    'user_prompt': user_prompt,
                    'generator_id': generator_id,
                    'user_name': user_name,
                    'user_id': user_id
                },
                metadata=metadata,
                priority=JobPriority.LOW,
                depends_on=[woocommerce_job_id]  # Wait for WooCommerce sync to complete
            )
            
            logger.info(f"Queued WordPress upload job: {wordpress_job_id}")
            
        except Exception as e:
            logger.error(f"Failed to trigger post-mockup jobs: {e}")
            # Don't re-raise - mockup was successful, post-processing failures shouldn't fail the mockup
    



# Global processors instance
_global_processors: Optional[JobProcessors] = None


def get_job_processors() -> JobProcessors:
    """Get or create the global job processors instance"""
    global _global_processors
    
    if _global_processors is None:
        _global_processors = JobProcessors()
    
    return _global_processors