"""
Accessory Mockup Generators - SOLID Principle Implementation
Specialized generators for accessories and small item product mockups
"""

import logging
from typing import List

from .base_generator import BaseMockupGenerator
from ..interfaces import MockupContextInterface
from ..models import MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class PhoneCaseMockupGenerator(BaseMockupGenerator):
    """Phone case mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate phone case mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic phone case design mockup. "
            "Show the design printed on a modern smartphone case, "
            "either on a phone or displayed separately. Clean tech aesthetic, "
            "professional product photography with modern lighting.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "phone_case_mockup"
    
    def get_display_name(self) -> str:
        return "Phone Case Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.PHONE_CASE]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_9_16, AspectRatio.RATIO_4_3, AspectRatio.RATIO_1_1]


class PinbackButtonGenerator(BaseMockupGenerator):
    """Pinback button mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate pinback button mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic pinback button mockup. "
            "Show the design as a circular collectible button badge "
            "with a professional metallic finish. Display on a clean surface "
            "or pinned to fabric. Collectible merchandise style.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "pinback_button"
    
    def get_display_name(self) -> str:
        return "Pinback Button"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.PINBACK_BUTTON]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_1_1, AspectRatio.RATIO_4_3]



class NotebookMockupGenerator(BaseMockupGenerator):
    """Notebook mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate notebook mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic notebook cover mockup. "
            "Show the design as a printed cover on a high-quality journal "
            "or notebook. Display it open or closed on a desk "
            "with professional stationary photography lighting.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "notebook_mockup"
    
    def get_display_name(self) -> str:
        return "Notebook Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.NOTEBOOK]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_9_16, AspectRatio.RATIO_4_3, AspectRatio.RATIO_1_1]


class MugMockupGenerator(BaseMockupGenerator):
    """Mug mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate mug mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic coffee mug mockup. "
            "Show the design printed on a white ceramic coffee mug "
            "on a clean surface with warm coffee shop lighting. "
            "Professional drinkware product photography.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "mug_mockup"
    
    def get_display_name(self) -> str:
        return "Mug Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.MUG]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_1_1, AspectRatio.RATIO_4_3]


class MagnetMockupGenerator(BaseMockupGenerator):
    """Magnet mockup generator"""
    
    def __init__(self, editing_service, priority: int = 2):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate magnet mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a premium custom magnet design. "
            "Show the design as a glossy square magnet on a refrigerator surface "
            "or magnetic whiteboard. Clean home setting with natural lighting, "
            "showcasing the vibrant colors and strong magnetic hold.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "magnet_mockup"
    
    def get_display_name(self) -> str:
        return "Magnet Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.MAGNET]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_1_1, AspectRatio.RATIO_4_3, AspectRatio.RATIO_16_9]


class CoastersMockupGenerator(BaseMockupGenerator):
    """Coasters set mockup generator"""
    
    def __init__(self, editing_service, priority: int = 2):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate coasters set mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a premium ceramic coasters set. "
            "Show a set of 4 square coasters with the design, displayed on "
            "a wooden table or coffee table setting. Include some coffee cups "
            "and a warm home atmosphere. Emphasize the cork backing and "
            "professional product presentation.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "coasters_mockup"
    
    def get_display_name(self) -> str:
        return "Coasters Set Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.COASTERS]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_1_1, AspectRatio.RATIO_4_3, AspectRatio.RATIO_16_9]


class ToteBagMockupGenerator(BaseMockupGenerator):
    """Tote bag mockup generator"""
    
    def __init__(self, editing_service, priority: int = 2):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate tote bag mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a custom canvas tote bag design. "
            "Show the design printed on a natural cotton tote bag, either "
            "being carried by someone in a casual outdoor setting or "
            "displayed flat on a clean surface. Emphasize the eco-friendly "
            "canvas material and vibrant print quality.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "tote_bag_mockup"
    
    def get_display_name(self) -> str:
        return "Tote Bag Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.TOTE_BAG]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_1_1, AspectRatio.RATIO_16_9, AspectRatio.RATIO_4_3]