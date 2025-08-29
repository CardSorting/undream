"""
Queue Manager - Initializes and manages the unified job queue system
Replaces all existing queue systems with a single, unified approach
"""

import asyncio
import logging
from typing import Optional, Dict, Any

from .unified_job_queue import UnifiedJobQueue, JobType, JobPriority, get_unified_queue
from .job_processors import get_job_processors

logger = logging.getLogger(__name__)


class QueueManager:
    """
    Manages the unified queue system and provides high-level interface
    for API operations. Replaces all existing queue managers.
    """
    
    def __init__(self):
        self._queue: Optional[UnifiedJobQueue] = None
        self._processors = get_job_processors()
        self._initialized = False
    
    async def initialize(self, 
                        image_service=None,
                        woocommerce_service=None,
                        editing_service=None,
                        seo_service=None,
                        wordpress_media_service=None):
        """
        Initialize the queue manager with required services
        
        Args:
            image_service: ImageOrchestrationService instance
            woocommerce_service: WooCommerceService instance
            editing_service: ImageEditingService instance
            seo_service: SEOOptimizationService instance
            wordpress_media_service: WordPress media service instance
        """
        if self._initialized:
            logger.warning("Queue manager already initialized")
            return
        
        # Configure processors with services
        self._processors.configure_services(
            image_service=image_service,
            woocommerce_service=woocommerce_service,
            editing_service=editing_service,
            seo_service=seo_service,
            wordpress_media_service=wordpress_media_service
        )
        
        # Get unified queue
        self._queue = await get_unified_queue()
        
        # Register processors
        self._queue.register_processor(JobType.IMAGE_GENERATION, self._processors.process_image_generation)
        self._queue.register_processor(JobType.IMAGE_EDITING, self._processors.process_image_editing)
        self._queue.register_processor(JobType.MOCKUP_CREATION, self._processors.process_mockup_creation)
        self._queue.register_processor(JobType.STICKER_CREATION, self._processors.process_sticker_creation)
        self._queue.register_processor(JobType.WORDPRESS_UPLOAD, self._processors.process_wordpress_upload)
        self._queue.register_processor(JobType.WOOCOMMERCE_SYNC, self._processors.process_woocommerce_sync)
        self._queue.register_processor(JobType.SEO_OPTIMIZATION, self._processors.process_seo_optimization)
        
        self._initialized = True
        logger.info("Queue manager initialized successfully")
    
    async def shutdown(self):
        """Shutdown the queue manager"""
        if self._queue:
            await self._queue.stop()
        self._initialized = False
        logger.info("Queue manager shut down")
    
    # High-level interface methods for API
    
    async def create_image(self, 
                          user_id: int, 
                          user_name: str, 
                          prompt: str,
                          aspect_ratio: str = "1:1",
                          priority: JobPriority = JobPriority.NORMAL) -> str:
        """
        Create a new image
        
        Returns:
            Job ID for tracking
        """
        self._ensure_initialized()
        
        input_data = {
            'user_id': user_id,
            'user_name': user_name,
            'prompt': prompt,
            'aspect_ratio': aspect_ratio
        }
        
        return await self._queue.submit_job(
            job_type=JobType.IMAGE_GENERATION,
            user_id=user_id,
            user_name=user_name,
            input_data=input_data,
            priority=priority
        )
    
    async def edit_image(self,
                        user_id: int,
                        user_name: str,
                        prompt: str,
                        processed_images: list,
                        mask_file_id: Optional[str] = None,
                        priority: JobPriority = JobPriority.NORMAL) -> str:
        """
        Edit an existing image
        
        Returns:
            Job ID for tracking
        """
        self._ensure_initialized()
        
        input_data = {
            'user_id': user_id,
            'user_name': user_name,
            'prompt': prompt,
            'processed_images': processed_images,
            'mask_file_id': mask_file_id
        }
        
        return await self._queue.submit_job(
            job_type=JobType.IMAGE_EDITING,
            user_id=user_id,
            user_name=user_name,
            input_data=input_data,
            priority=priority
        )
    
    async def create_mockup(self,
                           user_id: int,
                           user_name: str,
                           base_image_bytes: bytes,
                           product_category: str,
                           user_prompt: str = '',
                           aspect_ratio: str = '1:1',
                           priority: JobPriority = JobPriority.NORMAL) -> str:
        """
        Create product mockup
        
        Returns:
            Job ID for tracking
        """
        self._ensure_initialized()
        
        input_data = {
            'user_id': user_id,
            'user_name': user_name,
            'base_image_bytes': base_image_bytes,
            'product_category': product_category,
            'user_prompt': user_prompt,
            'aspect_ratio': aspect_ratio
        }
        
        return await self._queue.submit_job(
            job_type=JobType.MOCKUP_CREATION,
            user_id=user_id,
            user_name=user_name,
            input_data=input_data,
            priority=priority
        )
    
    async def create_sticker(self,
                            user_id: int,
                            user_name: str,
                            prompt: str,
                            priority: JobPriority = JobPriority.NORMAL) -> str:
        """
        Create sticker from text prompt - replaces sticker command logic
        
        Returns:
            Job ID for tracking
        """
        self._ensure_initialized()
        
        input_data = {
            'user_id': user_id,
            'user_name': user_name,
            'prompt': prompt
        }
        
        return await self._queue.submit_job(
            job_type=JobType.STICKER_CREATION,
            user_id=user_id,
            user_name=user_name,
            input_data=input_data,
            priority=priority
        )
    
    async def create_complete_product_workflow(self,
                                             user_id: int,
                                             user_name: str,
                                             base_image_bytes: bytes,
                                             product_category: str,
                                             original_prompt: str,
                                             aspect_ratio: str = '1:1',
                                             priority: JobPriority = JobPriority.NORMAL) -> Dict[str, str]:
        """
        Create complete product workflow: mockup -> SEO -> WooCommerce sync
        Uses job dependencies to ensure correct order and prevent loops
        
        Returns:
            Dictionary with job IDs for each step
        """
        self._ensure_initialized()
        
        # Step 1: Create mockup
        mockup_job_id = await self.create_mockup(
            user_id=user_id,
            user_name=user_name,
            base_image_bytes=base_image_bytes,
            product_category=product_category,
            user_prompt=original_prompt,
            aspect_ratio=aspect_ratio,
            priority=priority
        )
        
        # Step 2: SEO optimization (depends on mockup)
        seo_input_data = {
            'product_type': product_category,
            'original_prompt': original_prompt,
            'enhanced_metadata': None
        }
        
        seo_job_id = await self._queue.submit_job(
            job_type=JobType.SEO_OPTIMIZATION,
            user_id=user_id,
            user_name=user_name,
            input_data=seo_input_data,
            priority=priority,
            depends_on=[mockup_job_id]
        )
        
        # Step 3: WooCommerce sync (depends on both mockup and SEO)
        woocommerce_input_data = {
            'image_bytes': base_image_bytes,  # Will be replaced with mockup result
            'prompt': original_prompt,
            'user_name': user_name,
            'user_id': user_id,
            'product_type': product_category
        }
        
        woocommerce_job_id = await self._queue.submit_job(
            job_type=JobType.WOOCOMMERCE_SYNC,
            user_id=user_id,
            user_name=user_name,
            input_data=woocommerce_input_data,
            priority=priority,
            depends_on=[mockup_job_id, seo_job_id]
        )
        
        return {
            'mockup_job_id': mockup_job_id,
            'seo_job_id': seo_job_id,
            'woocommerce_job_id': woocommerce_job_id
        }
    
    async def upload_to_wordpress(self,
                                 user_id: int,
                                 user_name: str,
                                 image_bytes: bytes,
                                 filename: str,
                                 alt_text: Optional[str] = None,
                                 title: Optional[str] = None,
                                 priority: JobPriority = JobPriority.NORMAL) -> str:
        """
        Upload image to WordPress - replaces wordpress_upload_queue
        
        Returns:
            Job ID for tracking
        """
        self._ensure_initialized()
        
        input_data = {
            'image_bytes': image_bytes,
            'filename': filename,
            'alt_text': alt_text,
            'title': title
        }
        
        return await self._queue.submit_job(
            job_type=JobType.WORDPRESS_UPLOAD,
            user_id=user_id,
            user_name=user_name,
            input_data=input_data,
            priority=priority
        )
    
    async def sync_to_woocommerce(self,
                                 user_id: int,
                                 user_name: str,
                                 image_bytes: bytes,
                                 prompt: str,
                                 product_type: str = 'shirt',
                                 aspect_ratio: Optional[str] = None,
                                 priority: JobPriority = JobPriority.NORMAL) -> str:
        """
        Sync image as WooCommerce product - replaces sync_queue with enhanced categorization
        
        Args:
                    user_id: User ID
        user_name: User name  
            image_bytes: Image data to sync
            prompt: Original image prompt
            product_type: Explicit product type (optional)
            aspect_ratio: Image aspect ratio for auto-categorization
            priority: Job priority level
            
        Returns:
            Job ID for tracking
        """
        self._ensure_initialized()
        
        input_data = {
            'image_bytes': image_bytes,
            'prompt': prompt,
            'user_name': user_name,
            'user_id': user_id,
            'product_type': product_type,
            'aspect_ratio': aspect_ratio
        }
        
        return await self._queue.submit_job(
            job_type=JobType.WOOCOMMERCE_SYNC,
            user_id=user_id,
            user_name=user_name,
            input_data=input_data,
            priority=priority
        )
    
    async def sync_image_with_category_detection(self,
                                               user_id: int,
                                               user_name: str,
                                               image_bytes: bytes,
                                               prompt: str,
                                               aspect_ratio: str,
                                               priority: JobPriority = JobPriority.NORMAL) -> str:
        """
        Sync image with automatic product category detection based on aspect ratio
        Replaces the complex category mapping logic from sync_queue
        
        Returns:
            Job ID for tracking
        """
        return await self.sync_to_woocommerce(
            user_id=user_id,
            user_name=user_name,
            image_bytes=image_bytes,
            prompt=prompt,
            product_type=None,  # Let the processor auto-detect
            aspect_ratio=aspect_ratio,
            priority=priority
        )
    
    # Status and result methods
    
    async def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job status"""
        self._ensure_initialized()
        return await self._queue.get_job_status(job_id)
    
    async def get_job_result(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job result"""
        self._ensure_initialized()
        return await self._queue.get_job_result(job_id)
    
    async def wait_for_job_completion(self, 
                                    job_id: str, 
                                    timeout: float = 60.0) -> Optional[Dict[str, Any]]:
        """
        Wait for job completion and return result
        
        Args:
            job_id: Job to wait for
            timeout: Maximum wait time in seconds
            
        Returns:
            Job result or None if timeout/failed
        """
        self._ensure_initialized()
        
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            status = await self.get_job_status(job_id)
            
            if not status:
                return None
            
            if status['status'] == 'completed':
                return await self.get_job_result(job_id)
            elif status['status'] in ['failed', 'cancelled']:
                return None
            
            await asyncio.sleep(0.5)
        
        logger.warning(f"Job {job_id} timed out after {timeout}s")
        return None
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a job"""
        self._ensure_initialized()
        return await self._queue.cancel_job(job_id)
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        if not self._initialized or not self._queue:
            return {'initialized': False}
        
        return {
            'initialized': True,
            **self._queue.get_queue_stats()
        }
    
    def _ensure_initialized(self):
        """Ensure queue manager is initialized"""
        if not self._initialized:
            raise RuntimeError("Queue manager not initialized. Call initialize() first.")


# Global queue manager instance
_global_queue_manager: Optional[QueueManager] = None


def get_queue_manager() -> QueueManager:
    """Get or create the global queue manager instance"""
    global _global_queue_manager
    
    if _global_queue_manager is None:
        _global_queue_manager = QueueManager()
    
    return _global_queue_manager