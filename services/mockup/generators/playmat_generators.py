"""
Playmat Mockup Generators - SOLID Principle Implementation
Specialized generators for playmat product mockups
"""

import logging
from typing import List

from .base_generator import BaseMockupGenerator
from ..interfaces import MockupContextInterface
from ..models import MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class PlaymatProductShowcaseGenerator(BaseMockupGenerator):
    """Professional product showcase generator for playmats"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate professional playmat product showcase"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a professional gaming playmat product photo. "
            "Show it as a high-quality gaming mat laid flat on a wooden gaming table "
            "with subtle studio lighting. "
            "around the edges to show scale and context. Clean background, "
            "professional product photography style.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "playmat_product_showcase"
    
    def get_display_name(self) -> str:
        return "Playmat Product Showcase"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.PLAYMAT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_21_9]


class PlaymatLifestyleGenerator(BaseMockupGenerator):
    """Lifestyle photo generator for playmats in gaming environments"""
    
    def __init__(self, editing_service, priority: int = 2):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate lifestyle playmat photo with players"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a lifestyle photo showing the playmat in use. "
            "and cards in action. Warm ambient gaming room lighting, "
            "engaging gaming atmosphere, shows the mat being actively used.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "playmat_lifestyle"
    
    def get_display_name(self) -> str:
        return "Playmat Lifestyle Photo"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.PLAYMAT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_21_9]