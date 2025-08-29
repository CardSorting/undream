import logging
from typing import Dict, Optional, Any, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class MetadataService:
    """
    Service focused on managing image metadata and enrichment
    Handles metadata creation, enhancement, and standardization
    """
    
    def __init__(self):
        """Initialize metadata service"""
        pass
    
    def create_new_image_metadata(self, prompt: str, revised_prompt: str, aspect_ratio: str = "16:9", 
                                 generation_data: Optional[Dict] = None) -> Dict:
        """
        Create metadata for a newly generated image
        
        Args:
            prompt: Original user prompt
            revised_prompt: AI-revised prompt
            aspect_ratio: Image aspect ratio
            generation_data: Additional generation data
            
        Returns:
            Standardized metadata dictionary
        """
        metadata = {
            'type': 'new_image',
            'prompt': prompt,
            'revised_prompt': revised_prompt,
            'aspect_ratio': aspect_ratio,
            'created_at': datetime.utcnow().isoformat(),
            'enable_style_buttons': True,
            'generation_method': generation_data.get('generation_method', 'unknown') if generation_data else 'unknown'
        }
        
        # Add optional generation data
        if generation_data:
            metadata.update({
                'generation_id': generation_data.get('generation_id'),
                'model_version': generation_data.get('model_version'),
                'safety_ratings': generation_data.get('safety_ratings')
            })
        
        return metadata
    
    def create_style_transformation_metadata(self, original_prompt: str, style: str, 
                                           style_prompt: str, generation_data: Optional[Dict] = None) -> Dict:
        """
        Create metadata for style-transformed images
        
        Args:
            original_prompt: Original image prompt
            style: Applied style name
            style_prompt: Generated style-specific prompt
            generation_data: Additional generation data
            
        Returns:
            Style transformation metadata
        """
        metadata = {
            'type': 'style_transformation',
            'original_prompt': original_prompt,
            'style_applied': style,
            'style_prompt': style_prompt,
            'created_at': datetime.utcnow().isoformat(),
            'is_style_transformation': True,
            'enable_style_buttons': False  # Don't show style buttons on already styled images
        }
        
        if generation_data:
            metadata.update({
                'generation_method': generation_data.get('generation_method', 'unknown'),
                'generation_id': generation_data.get('generation_id')
            })
        
        return metadata
    
    def create_edit_metadata(self, edit_instruction: str, revised_prompt: str, 
                           reference_count: int = 0, has_mask: bool = False,
                           generation_number: int = 1) -> Dict:
        """
        Create metadata for edited images
        
        Args:
            edit_instruction: User's edit instruction
            revised_prompt: AI-revised edit prompt
            reference_count: Number of reference images used
            has_mask: Whether a mask was used for inpainting
            generation_number: Generation number in session
            
        Returns:
            Edit metadata dictionary
        """
        metadata = {
            'type': 'image_edit',
            'edit_instruction': edit_instruction,
            'revised_prompt': revised_prompt,
            'reference_count': reference_count,
            'has_mask': has_mask,
            'generation_number': generation_number,
            'created_at': datetime.utcnow().isoformat(),
            'is_reference_edit': reference_count > 0,
            'enable_style_buttons': False  # Edited images don't show style buttons
        }
        
        return metadata
    
    def create_aspect_ratio_metadata(self, original_prompt: str, aspect_ratio: str,
                                   generation_data: Optional[Dict] = None) -> Dict:
        """
        Create metadata for aspect ratio transformations
        
        Args:
            original_prompt: Original image prompt
            aspect_ratio: New aspect ratio
            generation_data: Additional generation data
            
        Returns:
            Aspect ratio transformation metadata
        """
        metadata = {
            'type': 'aspect_ratio_transformation',
            'original_prompt': original_prompt,
            'aspect_ratio': aspect_ratio,
            'created_at': datetime.utcnow().isoformat(),
            'enable_style_buttons': True  # Keep style buttons for aspect ratio changes
        }
        
        if generation_data:
            metadata.update({
                'generation_method': generation_data.get('generation_method', 'unknown'),
                'generation_id': generation_data.get('generation_id')
            })
        
        return metadata
    
    def add_sync_metadata(self, metadata: Dict, sync_job_id: Optional[str], 
                         woocommerce_enabled: bool) -> Dict:
        """
        Add WooCommerce sync metadata to existing metadata
        
        Args:
            metadata: Existing metadata dictionary
            sync_job_id: WooCommerce sync job ID
            woocommerce_enabled: Whether WooCommerce sync is enabled
            
        Returns:
            Updated metadata with sync information
        """
        sync_metadata = {
            'sync_job_id': sync_job_id,
            'woocommerce_enabled': woocommerce_enabled,
            'sync_queued_at': datetime.utcnow().isoformat() if sync_job_id else None
        }
        
        metadata.update(sync_metadata)
        return metadata
    
    def enhance_metadata_for_accessibility(self, metadata: Dict, image_bytes: bytes) -> Dict:
        """
        Enhance metadata with accessibility information
        
        Args:
            metadata: Existing metadata
            image_bytes: Image data for analysis
            
        Returns:
            Enhanced metadata with accessibility info
        """
        # This would integrate with the ImageMetadataEnhancer if available
        # For now, add basic accessibility metadata
        accessibility_metadata = {
            'has_alt_text': 'revised_prompt' in metadata,
            'alt_text_source': 'ai_generated' if 'revised_prompt' in metadata else 'none',
            'accessibility_enhanced': False  # Set to True when using ImageMetadataEnhancer
        }
        
        metadata.update(accessibility_metadata)
        return metadata
    
    def get_display_metadata(self, metadata: Dict) -> Dict:
        """
        Extract metadata suitable for Discord display
        
        Args:
            metadata: Full metadata dictionary
            
        Returns:
            Filtered metadata for display purposes
        """
        display_fields = [
            'type', 'prompt', 'revised_prompt', 'edit_instruction',
            'original_prompt', 'style_applied', 'aspect_ratio',
            'generation_number', 'reference_count', 'has_mask',
            'is_style_transformation', 'is_reference_edit',
            'enable_style_buttons'
        ]
        
        return {key: value for key, value in metadata.items() if key in display_fields}
    
    def validate_metadata(self, metadata: Dict) -> Tuple[bool, Optional[str]]:
        """
        Validate metadata structure and required fields
        
        Args:
            metadata: Metadata dictionary to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        required_fields = ['type', 'created_at']
        
        for field in required_fields:
            if field not in metadata:
                return False, f"Missing required field: {field}"
        
        # Validate metadata type
        valid_types = ['new_image', 'style_transformation', 'image_edit', 'aspect_ratio_transformation']
        if metadata['type'] not in valid_types:
            return False, f"Invalid metadata type: {metadata['type']}"
        
        return True, None