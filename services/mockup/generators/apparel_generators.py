"""
Apparel Mockup Generators - SOLID Principle Implementation
Specialized generators for clothing and apparel product mockups
"""

import logging
from typing import List

from .base_generator import BaseMockupGenerator
from ..interfaces import MockupContextInterface
from ..models import MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class ShirtMockupGenerator(BaseMockupGenerator):
    """T-shirt mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate t-shirt mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic t-shirt design mockup. "
            "Show the design printed on a high-quality cotton t-shirt, "
            "either laid flat or worn by a model. Clean background, "
            "professional apparel photography with good lighting.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "shirt_mockup"
    
    def get_display_name(self) -> str:
        return "T-Shirt Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.SHIRT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_1_1, AspectRatio.RATIO_16_9, AspectRatio.RATIO_9_16]


class HoodieMockupGenerator(BaseMockupGenerator):
    """Hoodie mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate hoodie mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic hoodie design mockup. "
            "Show the design printed on a comfortable pullover hoodie, "
            "either laid flat or worn casually. Urban streetwear style, "
            "professional apparel photography with modern lighting.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "hoodie_mockup"
    
    def get_display_name(self) -> str:
        return "Hoodie Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.HOODIE]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_1_1, AspectRatio.RATIO_16_9, AspectRatio.RATIO_9_16]


class SweatshirtMockupGenerator(BaseMockupGenerator):
    """Sweatshirt mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate sweatshirt mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic sweatshirt design mockup. "
            "Show the design printed on a cozy crewneck sweatshirt, "
            "either laid flat or styled casually. Comfortable casual wear, "
            "professional apparel photography with soft lighting.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "sweatshirt_mockup"
    
    def get_display_name(self) -> str:
        return "Sweatshirt Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.SWEATSHIRT]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_1_1, AspectRatio.RATIO_16_9, AspectRatio.RATIO_9_16]