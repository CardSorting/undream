"""
Base Mockup Generator - SOLID Principle Implementation
Abstract base class for all mockup generators following the new interface
"""

import logging
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

from ..interfaces import MockupGeneratorInterface, MockupContextInterface
from ..models import MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class BaseMockupGenerator(MockupGeneratorInterface):
    """
    Abstract base class for mockup generators - SOLID: Single Responsibility
    Provides common functionality while enforcing interface compliance
    """
    
    def __init__(self, editing_service, priority: int = 5):
        self.editing_service = editing_service
        self._priority = priority
    
    @abstractmethod
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate a mockup based on context - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_generator_id(self) -> str:
        """Get unique generator identifier - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_display_name(self) -> str:
        """Get human-readable display name - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_supported_categories(self) -> List[MockupCategory]:
        """Get supported product categories - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        """Get supported aspect ratios - must be implemented by subclasses"""
        pass
    
    def get_priority(self) -> int:
        """Get generation priority (lower = higher priority)"""
        return self._priority
    
    def can_handle(self, context: MockupContextInterface) -> bool:
        """Check if generator can handle the context"""
        # Default implementation checks category and aspect ratio support
        category_supported = context.category in self.get_supported_categories()
        aspect_ratio_supported = context.aspect_ratio in self.get_supported_aspect_ratios()
        
        return category_supported and aspect_ratio_supported
    
    async def _edit_with_flux_kontext(self, prompt: str, context: MockupContextInterface) -> MockupResult:
        """
        Execute image editing with FLUX.1 Kontext service
        Common method for all generators to use
        """
        try:
            logger.info(f"Executing FLUX.1 Kontext with generator {self.get_generator_id()}")
            
            # Execute the editing
            # Prepare reference images in the expected format
            import base64
            base64_data = base64.b64encode(context.base_image_bytes).decode('utf-8')
            reference_images = [{
                'base64': base64_data,
                'bytes': context.base_image_bytes,
                'filename': 'mockup_base_image.png',
                'content_type': 'image/png'
            }]
            
            result = await self.editing_service.edit_image_with_reference(
                prompt=prompt,
                reference_images=reference_images
            )
            
            if result and 'image_bytes' in result:
                return MockupResult.success_result(
                    job_id="",  # Will be set by orchestrator
                    image_bytes=result['image_bytes'],
                    generator_id=self.get_generator_id(),
                    metadata={
                        'prompt_used': prompt,
                        'original_prompt': context.original_prompt,
                        'category': context.category.value,
                        'aspect_ratio': context.aspect_ratio.value,
                        'user_name': getattr(context.user_info, 'user_name', 'unknown'),
                        'edit_instruction': result.get('edit_instruction', ''),
                        'generation_method': result.get('generation_method', 'flux_kontext'),
                        'revised_prompt': result.get('revised_prompt', prompt),
                        'safety_check': result.get('safety_check', False)
                    }
                )
            else:
                return MockupResult.failure_result(
                    job_id="",
                    error_message=f"FLUX.1 Kontext editing failed: no image returned",
                    generator_id=self.get_generator_id()
                )
                
        except Exception as e:
            error_msg = f"FLUX.1 Kontext editing failed: {str(e)}"
            logger.error(f"Generator {self.get_generator_id()}: {error_msg}")
            return MockupResult.failure_result(
                job_id="", 
                error_message=error_msg,
                generator_id=self.get_generator_id()
            )
    
    def _validate_context(self, context: MockupContextInterface) -> List[str]:
        """Validate context for this generator"""
        errors = []
        
        # Check if we can handle this context
        if not self.can_handle(context):
            errors.append(f"Generator {self.get_generator_id()} cannot handle category {context.category} with aspect ratio {context.aspect_ratio}")
        
        # Validate image data
        if not context.base_image_bytes:
            errors.append("Base image bytes are empty")
        elif len(context.base_image_bytes) < 1024:  # Minimum 1KB
            errors.append("Base image too small")
        
        # Validate prompt
        if not context.original_prompt or len(context.original_prompt.strip()) < 3:
            errors.append("Original prompt is too short")
        
        return errors
    
    def _create_enhanced_prompt(self, base_prompt: str, context: MockupContextInterface) -> str:
        """Create enhanced prompt with context information"""
        # Add user preferences or metadata if available
        enhanced_prompt = base_prompt
        
        # Add style hints from metadata if available
        if hasattr(context, 'metadata') and context.metadata:
            if 'style_preference' in context.metadata:
                style = context.metadata['style_preference']
                enhanced_prompt += f" Style: {style}."
            
            if 'color_preference' in context.metadata:
                color = context.metadata['color_preference']
                enhanced_prompt += f" Color scheme: {color}."
        
        return enhanced_prompt
    
    def get_generator_info(self) -> Dict[str, Any]:
        """Get comprehensive generator information"""
        return {
            'generator_id': self.get_generator_id(),
            'display_name': self.get_display_name(),
            'priority': self.get_priority(),
            'supported_categories': [cat.value for cat in self.get_supported_categories()],
            'supported_aspect_ratios': [ar.value for ar in self.get_supported_aspect_ratios()],
            'class_name': self.__class__.__name__
        }