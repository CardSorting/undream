"""
General Mockup Generator - SOLID Principle Implementation
Fallback generator for general purpose mockup generation
"""

import logging
from typing import List

from .base_generator import BaseMockupGenerator
from ..interfaces import MockupContextInterface
from ..models import MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class GeneralProductGenerator(BaseMockupGenerator):
    """General-purpose product generator for uncategorized items"""
    
    def __init__(self, editing_service, priority: int = 10):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate general product mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a clean product mockup with professional presentation. "
            "Show it as a high-quality print or digital display with studio lighting, "
            "neutral background, suitable for general product photography.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "general_product"
    
    def get_display_name(self) -> str:
        return "General Product Display"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.GENERAL]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return list(AspectRatio)  # Supports all aspect ratios as fallback
    
    def can_handle(self, context: MockupContextInterface) -> bool:
        """General generator can handle any context as fallback"""
        return True  # Always returns True to serve as universal fallback