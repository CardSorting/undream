"""
Print Product Mockup Generators - SOLID Principle Implementation
Specialized generators for print products and paper-based items
"""

import logging
from typing import List

from .base_generator import BaseMockupGenerator
from ..interfaces import MockupContextInterface
from ..models import MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class PosterFramedGenerator(BaseMockupGenerator):
    """Framed poster mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate framed poster mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic framed poster mockup. "
            "Show the design as a high-quality print in a modern frame "
            "hanging on a clean wall with gallery lighting. "
            "Professional art presentation style.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "poster_framed"
    
    def get_display_name(self) -> str:
        return "Framed Poster"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.POSTER]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_9_16, AspectRatio.RATIO_4_3]


class CanvasGalleryGenerator(BaseMockupGenerator):
    """Gallery canvas print mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate gallery canvas mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic canvas gallery print mockup. "
            "Show the design as a stretched canvas print mounted on a gallery wall "
            "with professional museum-quality lighting. Clean modern gallery setting.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "canvas_gallery"
    
    def get_display_name(self) -> str:
        return "Canvas Gallery Print"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.CANVAS]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_9_16, AspectRatio.RATIO_1_1]


class BusinessCardMockupGenerator(BaseMockupGenerator):
    """Business card mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate business card mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic business card mockup. "
            "Show the design as a professional business card "
            "on a clean desk surface with corporate lighting. "
            "High-quality cardstock, professional presentation.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "business_card_mockup"
    
    def get_display_name(self) -> str:
        return "Business Card Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.BUSINESS_CARD]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_4_3]


class InstantFilmMockupGenerator(BaseMockupGenerator):
    """Instant film print mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate instant film mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic instant film photo mockup. "
            "Show the design as a vintage Polaroid-style instant photo "
            "with the classic white border. Nostalgic vintage aesthetic, "
            "soft natural lighting with slight film grain.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "instant_film_mockup"
    
    def get_display_name(self) -> str:
        return "Instant Film Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.INSTANT_FILM]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_1_1, AspectRatio.RATIO_9_16, AspectRatio.RATIO_4_3]


class ATCProductDisplayGenerator(BaseMockupGenerator):
    """Artist Trading Card product display generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate ATC product display mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic Artist Trading Card mockup. "
            "Show the design as a professional trading card "
            "displayed in a protective sleeve or holder. "
            "Collectible card game aesthetic with clean presentation.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "atc_product_display"
    
    def get_display_name(self) -> str:
        return "ATC Product Display"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.ATC]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_9_16, AspectRatio.RATIO_1_1]


class ATCCollectionGenerator(BaseMockupGenerator):
    """Artist Trading Card collection mockup generator"""
    
    def __init__(self, editing_service, priority: int = 2):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate ATC collection mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a realistic Artist Trading Card collection mockup. "
            "Show the card as part of a collector's display "
            "with other cards arranged in a binder or collection case. "
            "Trading card community aesthetic.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "atc_collection"
    
    def get_display_name(self) -> str:
        return "ATC Collection Display"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.ATC]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_9_16, AspectRatio.RATIO_1_1]


class PosterMockupGenerator(BaseMockupGenerator):
    """Poster mockup generator"""
    
    def __init__(self, editing_service, priority: int = 1):
        super().__init__(editing_service, priority)
    
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate poster mockup"""
        validation_errors = self._validate_context(context)
        if validation_errors:
            return MockupResult.failure_result(
                job_id="",
                error_message=f"Validation failed: {', '.join(validation_errors)}",
                generator_id=self.get_generator_id()
            )
        
        prompt = self._create_enhanced_prompt(
            "Transform this artwork into a premium poster design mockup. "
            "Show the design as a high-quality poster in a modern frame "
            "hanging on a clean wall, or displayed in a poster showcase. "
            "Professional gallery lighting, sharp print quality on premium "
            "matte paper, emphasizing vibrant colors and fine details.",
            context
        )
        
        return await self._edit_with_flux_kontext(prompt, context)
    
    def get_generator_id(self) -> str:
        return "poster_mockup"
    
    def get_display_name(self) -> str:
        return "Poster Mockup"
    
    def get_supported_categories(self) -> List[MockupCategory]:
        return [MockupCategory.POSTER]
    
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        return [AspectRatio.RATIO_16_9, AspectRatio.RATIO_4_3, AspectRatio.RATIO_3_4, AspectRatio.RATIO_1_1]