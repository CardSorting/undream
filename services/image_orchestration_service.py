import logging
from typing import Optional, Dict, Tuple, List
from .image_generation_service import ImageGenerationService
from .auth_service import AuthService
from .metadata_service import MetadataService
from .image_editing_service import ImageEditingService
from .image_editing_adapter import ImageEditingAdapter
# MockupSystemV2 removed - now using unified queue system
from .queue_manager import get_queue_manager
from .woocommerce_service_v2 import WooCommerceService

logger = logging.getLogger(__name__)

class ImageOrchestrationService:
    """
    Main orchestration service that coordinates specialized image services
    Fully migrated to SOLID-compliant mockup system
    """
    
    def __init__(self, openai_api_key: str, fal_api_key: Optional[str] = None, woocommerce_service=None):
        """
        Initialize the image orchestration service with SOLID-compliant architecture
        
        Args:
            openai_api_key: OpenAI API key for gpt-image-1 image generation
            fal_api_key: FAL AI API key for FLUX.1 Kontext image editing
            woocommerce_service: Optional WooCommerce service for product syncing
        """
        # Initialize specialized services
        self.generation_service = ImageGenerationService(openai_api_key)
        self.auth_service = AuthService()
        self.metadata_service = MetadataService()
        
        # Use FAL AI for image editing and mockup generation
        if fal_api_key:
            fal_service = ImageEditingService(fal_api_key)
            self.editing_service = ImageEditingAdapter(fal_service)
            # Mockup functionality handled by unified queue system
            self.mockup_system = None  # Mockup functionality handled by unified queue
            logger.info("FAL AI FLUX.1 Kontext image editing service initialized")
            logger.info("Mockup functionality integrated with unified queue system")
        else:
            self.editing_service = None
            self.mockup_system = None
            logger.info("Image editing and mockup services disabled - no API key provided")
        
        # Initialize unified queue manager reference for WooCommerce operations
        self.queue_manager = get_queue_manager()
        self.sync_queue = self.queue_manager  # Compatibility alias
        
        # Store WooCommerce service reference
        self.woocommerce_service = woocommerce_service
        
        logger.info("Using SOLID Compliant WooCommerce service v2.0")
    
    @property
    def wordpress_media_service(self):
        """Expose WordPress media service for unified queue system"""
        if self.woocommerce_service:
            return self.woocommerce_service.wordpress_media_service
        return None
    
    async def create_new_image(self, user_id: int, prompt: str, session_id: str = None, 
                              user_name: str = None, aspect_ratio: str = "16:9") -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Create a fresh new image using the generation service
        
        Args:
            user_id: User ID
            session_id: Session ID (if None, will generate one)
            prompt: User's image prompt
            user_name: User name for WooCommerce sync
            aspect_ratio: Image aspect ratio
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        # Create new session
        session_id = self.auth_service.create_session(user_id, session_id, prompt)
        
        # Generate new image
        image_result = await self.generation_service.generate_new_image(prompt, aspect_ratio)
        
        # Check if image_result contains an error instead of image data
        if image_result and 'error' in image_result:
            # Return error information for API client to display
            error_metadata = {
                'error': image_result.get('error'),
                'message': image_result.get('message', 'Image generation failed'),
                'retry_suggested': image_result.get('retry_suggested', True),
                'session_id': session_id
            }
            return None, error_metadata, False
        
        image_bytes = image_result['image_bytes'] if image_result else None
        
        if image_bytes:
            # Create metadata
            metadata = self.metadata_service.create_new_image_metadata(
                prompt=prompt,
                revised_prompt=image_result.get('revised_prompt', prompt),
                aspect_ratio=aspect_ratio
            )
            metadata['session_id'] = session_id
            metadata['is_edit'] = False
            
            # Store image info for later product creation (after mockup completion)
            # Do NOT queue immediate WooCommerce sync - wait for mockup completion
            metadata['pending_woocommerce_sync'] = True
            metadata['woocommerce_user_name'] = user_name
            metadata['woocommerce_user_id'] = user_id
            
            logger.info(f"Generated new image for user {user_id} - WooCommerce sync will occur after mockup creation")
            return image_bytes, metadata, False
        
        return None, None, False
    
    async def apply_style_transformation(self, user_id: int, original_prompt: str, 
                                       style: str, user_name: str = None) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Apply a style transformation to create a new styled image
        
        Args:
            user_id: User ID
            original_prompt: Original image prompt
            style: Style to apply
            user_name: User name for WooCommerce sync
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        # Create styled prompt
        styled_prompt = self.generation_service.apply_style_template(original_prompt, style)
        
        # Generate styled image
        image_bytes = await self.generation_service.generate_image(styled_prompt, "16:9")
        
        if image_bytes:
            # Create metadata
            metadata = self.metadata_service.create_image_metadata(
                prompt=styled_prompt,
                aspect_ratio="16:9",
                session_id=None,
                is_edit=True,
                style_applied=style
            )
            
            logger.info(f"Applied {style} style transformation for user {user_id}")
            return image_bytes, metadata, True
        
        return None, None, False
    
    async def edit_image_with_reference(self, user_id: int, channel_id: int, prompt: str, 
                                       reference_images: List[Dict], mask_file_id: Optional[str] = None) -> Tuple[Optional[bytes], Optional[Dict], bool]:
        """
        Edit an image using reference images and optional mask
        
        Args:
            user_id: User ID
            channel_id: Channel ID
            prompt: Edit instruction
            reference_images: List of image data dicts
            mask_file_id: Optional mask file ID for inpainting
            
        Returns:
            Tuple of (image_bytes, metadata, is_edit)
        """
        if not self.editing_service:
            logger.warning("Image editing service not available")
            return None, None, False
        
        if not reference_images:
            logger.warning("No reference images provided for editing")
            return None, None, False
        
        try:
            # Use the first reference image as base
            base_image = reference_images[0]
            
            # Edit the image
            edited_bytes = await self.editing_service.edit_image_with_reference(
                base_image['bytes'], prompt
            )
            
            if edited_bytes:
                # Create metadata
                metadata = self.metadata_service.create_image_metadata(
                    prompt=prompt,
                    aspect_ratio="16:9",
                    session_id=None,
                    is_edit=True,
                    edit_instruction=prompt
                )
                
                logger.info(f"Edited image for user {user_id}")
                return edited_bytes, metadata, True
            
        except Exception as e:
            logger.error(f"Error editing image: {e}")
        
        return None, None, False
    
    async def process_attachments(self, attachments) -> Tuple[List[Dict], Optional[str]]:
        """
        Process image attachments for image editing
        
        Args:
            attachments: List of image attachment objects
            
        Returns:
            Tuple of (processed_images, error_message)
        """
        if not self.editing_service:
            return [], "Image editing service not available - FAL API key required"
        
        return await self.editing_service.process_image_attachments(attachments)
    
    async def generate_product_mockups(self, image_bytes: bytes, original_prompt: str, 
                                     user_name: str, user_id: int, product_category: str, 
                                     username: Optional[str] = None) -> List[Dict]:
        """
        Generate product mockups for a specific category using the SOLID-compliant system
        
        Args:
            image_bytes: Original generated image bytes
            original_prompt: Original image prompt
            user_name: User name
            user_id: User ID
            product_category: Product category for mockup generation
            
        Returns:
            List of mockup dictionaries
        """
        if not self.mockup_system:
            logger.warning("Mockup system not available")
            return []
        
        try:
            # Initialize system if needed
            await self.mockup_system.initialize()
            
            # Generate mockup using SOLID-compliant system
            result = await self.mockup_system.generate_mockup(
                image_bytes=image_bytes,
                product_category=product_category,
                user_prompt=original_prompt,
                user_id=user_id,
                user_name=user_name,
                aspect_ratio="16:9"  # Default for most products
            )
            
            if result and result.get('success'):
                logger.info(f"Generated mockup for {product_category}")
                return [result]
            else:
                logger.warning(f"Failed to generate mockup for {product_category}")
                return []
            
        except Exception as e:
            logger.error(f"Error generating product mockups: {e}")
            return []
    
    async def generate_single_product_mockup(self, base_image_bytes: bytes, original_prompt: str, 
                                           user_name: str, user_id: int, product_category: str, 
                                           priority: str = "normal") -> Dict:
        """
        Generate a single product mockup using unified queue system
        
        Args:
            base_image_bytes: Original image bytes
            original_prompt: Original prompt used to generate the image
            user_name: User name
            user_id: User ID
            product_category: Product category for mockup
            priority: Priority level for processing
            
        Returns:
            Dict with success status, request_id for tracking
        """
        try:
            # Use unified queue system for mockup generation
            job_id = await self.queue_manager.create_mockup(
                user_id=user_id,
                user_name=user_name,
                base_image_bytes=base_image_bytes,
                product_category=product_category,
                user_prompt=original_prompt,
                aspect_ratio="1:1"
            )
            
            logger.info(f"Submitted mockup job {job_id} to unified queue for {product_category}")
            
            # Return immediate success with tracking ID
            return {
                'success': True,
                'request_id': job_id,
                'status': 'queued',
                'message': f'{product_category} mockup queued for processing'
            }
                
        except ValueError as e:
            # Handle duplicate requests
            logger.warning(f"Duplicate mockup request: {e}")
            return {
                'success': False,
                'error_message': f"Duplicate request: {str(e)}",
                'error_type': 'duplicate'
            }
        except RuntimeError as e:
            # Handle queue full
            logger.error(f"Queue capacity exceeded: {e}")
            return {
                'success': False,
                'error_message': f"System busy: {str(e)}",
                'error_type': 'capacity'
            }
        except Exception as e:
            logger.error(f"Error in generate_single_product_mockup: {e}")
            return {
                'success': False,
                'error_message': f"Error queueing mockup: {str(e)}",
                'error_type': 'system'
            }
    
    async def queue_category_product_sync(self, image_bytes: bytes, prompt: str, 
                                        user_name: str, user_id: int, product_category: str):
        """
        Queue WooCommerce product sync for specific category using SOLID-compliant architecture
        
        Args:
            image_bytes: Product mockup image bytes
            prompt: Original image prompt
            user_name: User name
            user_id: User ID
            product_category: Product category (shirt, hoodie, phone_case, etc.)
        """
        if not self.woocommerce_service:
            logger.warning("WooCommerce service not available for category product sync")
            return
        
        try:
            # Use the extensible product factory to create category-specific product
            sync_data = {
                "image_bytes": image_bytes,
                "prompt": prompt,
                "user_name": user_name,
                "user_id": user_id,
                "product_category": product_category,
                "sync_type": "category_product"
            }
            
            # Queue the sync operation using unified queue
            if self.queue_manager:
                await self.queue_manager.sync_image_with_category_detection(
                    user_id=user_id,
                    user_name=user_name,
                    image_bytes=image_bytes,
                    prompt=prompt,
                    aspect_ratio="1:1"  # Default aspect ratio for category products
                )
                logger.info(f"Queued {product_category} product sync for user {user_name}")
            
        except Exception as e:
            logger.error(f"Error queuing {product_category} product sync: {e}")
    
    def get_session_info(self, user_id: int, channel_id: int) -> Optional[Dict]:
        """Get information about user's active session"""
        session_id = f"channel_{channel_id}"
        session_obj = self.auth_service.get_session(user_id, session_id)
        if session_obj:
            return {
                'generation_count': session_obj.generation_count,
                'created_at': session_obj.created_at,
                'last_activity': session_obj.last_activity,
                'is_active': session_obj.is_active,
                'session_id': session_obj.session_id
            }
        return None
    
    def end_session(self, user_id: int, channel_id: int) -> Tuple[bool, Optional[Dict]]:
        """End user's editing session"""
        session_id = f"channel_{channel_id}"
        session_obj = self.auth_service.get_session(user_id, session_id)
        
        if not session_obj:
            return False, None
        
        session_info = {
            'generation_count': session_obj.generation_count,
            'duration_minutes': (session_obj.last_activity - session_obj.created_at).total_seconds() / 60,
            'session_id': session_obj.session_id
        }
        
        success = self.auth_service.end_session(user_id, session_id)
        return success, session_info
    
    async def start_sync_queue(self):
        """Start the WooCommerce sync queue worker (unified queue compatibility)"""
        # Unified queue starts automatically when initialized
        logger.info("WooCommerce sync queue (unified) is already running")
    
    async def stop_sync_queue(self):
        """Stop the WooCommerce sync queue worker (unified queue compatibility)"""
        # Unified queue managed by bot shutdown, no individual stopping needed
        logger.info("WooCommerce sync queue (unified) will stop with bot shutdown")
    
    async def get_sync_status(self, job_id: str) -> Optional[Dict]:
        """Get status of a WooCommerce sync job"""
        if self.queue_manager:
            return await self.queue_manager.get_job_status(job_id)
        return None
    
    def get_sync_stats(self) -> Dict:
        """Get WooCommerce sync queue statistics"""
        if self.queue_manager:
            return self.queue_manager.get_queue_stats()
        return {}
    
    def get_service_stats(self) -> Dict:
        """Get overall service statistics"""
        stats = {
            "generation_service": True,
            "session_service": True,
            "metadata_service": True,
            "editing_service": self.editing_service is not None,
            "mockup_system": True,  # Now integrated with unified queue system
            "sync_queue": self.sync_queue is not None,
            "woocommerce_service": self.woocommerce_service is not None
        }
        
        if self.sync_queue:
            stats["sync_stats"] = self.get_sync_stats()
        
        return stats
    
    async def _queue_sync_job(self, image_bytes: bytes, prompt: str, user_name: str, 
                             user_id: int, aspect_ratio: str) -> Optional[str]:
        """
        Queue a WooCommerce sync job (internal helper)
        
        Returns:
            Sync job ID if queued successfully, None otherwise
        """
        if not self.queue_manager:
            return None
        
        try:
            job_id = await self.queue_manager.sync_image_with_category_detection(
                user_id=user_id,
                user_name=user_name,
                image_bytes=image_bytes,
                prompt=prompt,
                aspect_ratio=aspect_ratio
            )
            return job_id
        except Exception as e:
            logger.error(f"Error queuing sync job: {e}")
            return None
    
    async def _queue_sync_job_with_mockups(self, main_image_bytes: bytes, prompt: str, user_name: str, 
                                         user_id: int, aspect_ratio: str, mockups: List[Dict]) -> Optional[str]:
        """
        Queue WooCommerce sync job for main image and additional mockups
        
        Args:
            main_image_bytes: Main generated image bytes
            prompt: Original image prompt
            user_name: User name
            user_id: User ID
            aspect_ratio: Image aspect ratio
            mockups: List of additional mockup images
            
        Returns:
            Sync job ID if queued successfully, None otherwise
        """
        # Queue main image sync
        main_job_id = await self._queue_sync_job(
            main_image_bytes, prompt, user_name, user_id, aspect_ratio
        )
        
        # Queue additional mockups
        for mockup in mockups:
            if mockup.get('success') and mockup.get('image_bytes'):
                await self._queue_sync_job(
                    mockup['image_bytes'], f"{prompt} - {mockup.get('type', 'Mockup')}", 
                    user_name, user_id, aspect_ratio
                )
        
        return main_job_id
