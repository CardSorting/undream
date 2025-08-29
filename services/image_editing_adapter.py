"""
Image Editing Adapter - Provides unified interface for different image editing services
"""

import logging
from typing import Optional, Dict, Tuple, List

logger = logging.getLogger(__name__)


class ImageEditingAdapter:
    """
    Adapter that provides a unified interface for different image editing services
    This allows the mockup system to work with various image editing backends
    """
    
    def __init__(self, editing_service):
        """
        Initialize the adapter with an editing service
        
        Args:
            editing_service: Image editing service instance (e.g., ImageEditingService)
        """
        self.editing_service = editing_service
        self.service_type = type(editing_service).__name__
        logger.info(f"Image editing adapter initialized with {self.service_type}")
    
    async def edit_image_with_reference(self, prompt: str, reference_images: List[Dict], 
                                       mask_file_id: Optional[str] = None) -> Optional[Dict]:
        """
        Edit an image using the underlying editing service
        
        Args:
            prompt: Edit instruction
            reference_images: List of reference images
            mask_file_id: Optional mask file ID
            
        Returns:
            Dictionary with edited image data or None if failed
        """
        try:
            return await self.editing_service.edit_image_with_reference(
                prompt, reference_images, mask_file_id
            )
        except Exception as e:
            logger.error(f"Error in image editing adapter: {e}")
            return None
    
    async def edit_existing_session_image(self, response_id: str, prompt: str) -> Optional[Dict]:
        """
        Edit existing image in an active session
        
        Args:
            response_id: Active session response ID
            prompt: Edit instruction
            
        Returns:
            Dictionary with edited image data or None if failed
        """
        try:
            return await self.editing_service.edit_existing_session_image(response_id, prompt)
        except Exception as e:
            logger.error(f"Error in session image editing adapter: {e}")
            return None
    

    
    def validate_edit_request(self, prompt: str, reference_images: List[Dict]) -> Tuple[bool, Optional[str]]:
        """
        Validate an image edit request
        
        Args:
            prompt: Edit instruction
            reference_images: List of reference images
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            return self.editing_service.validate_edit_request(prompt, reference_images)
        except Exception as e:
            logger.error(f"Error validating edit request in adapter: {e}")
            return False, f"Validation error: {str(e)}"
    
    def get_supported_image_formats(self) -> List[str]:
        """
        Get list of supported image formats for editing
        
        Returns:
            List of supported file extensions
        """
        try:
            return self.editing_service.get_supported_image_formats()
        except Exception as e:
            logger.error(f"Error getting supported formats in adapter: {e}")
            return ['.png', '.jpg', '.jpeg', '.webp', '.gif']
    
    def get_max_file_size(self) -> int:
        """
        Get maximum file size for image editing
        
        Returns:
            Maximum file size in bytes
        """
        try:
            return self.editing_service.get_max_file_size()
        except Exception as e:
            logger.error(f"Error getting max file size in adapter: {e}")
            return 20 * 1024 * 1024  # 20MB default
    
    async def disconnect(self):
        """Disconnect from the editing service"""
        try:
            if hasattr(self.editing_service, 'disconnect'):
                await self.editing_service.disconnect()
                logger.info(f"Disconnected from {self.service_type}")
        except Exception as e:
            logger.error(f"Error disconnecting from {self.service_type}: {e}")