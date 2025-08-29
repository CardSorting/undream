"""
Simple Mockup Service - Clean adapter for existing mockup system
Uses the existing SOLID-compliant mockup system with a simplified interface
"""

import logging
from typing import Dict, Any, Optional
import asyncio

from .mockup.models import (
    MockupCategory, AspectRatio, MockupContext, UserInfo, MockupJobPriority
)
from .mockup.core import MockupOrchestrator, MockupExecutor
from .mockup.registry import MockupRegistry
from .mockup.queue import MockupQueue
from .mockup.validators import MockupValidator
from .image_editing_service import ImageEditingService

logger = logging.getLogger(__name__)


class SimpleMockupService:
    """
    Simplified interface to the existing mockup system
    Single responsibility: Generate product mockups
    """
    
    def __init__(self, editing_service: ImageEditingService):
        self.editing_service = editing_service
        self._initialized = False
        self.orchestrator = None
    
    async def initialize(self):
        """Initialize the mockup system"""
        if self._initialized:
            return
        
        try:
            # Set up components using existing SOLID architecture
            registry = MockupRegistry()
            validator = MockupValidator()
            queue = MockupQueue()
            executor = MockupExecutor(registry, validator)
            
            # Create a basic configuration
            from .mockup.models import MockupConfiguration
            config = MockupConfiguration()
            
            # Initialize the orchestrator with configuration
            self.orchestrator = MockupOrchestrator(
                registry=registry,
                executor=executor,
                queue=queue,
                validator=validator,
                config=config
            )
            
            # Register all available generators
            await self._register_generators(registry)
            
            self._initialized = True
            logger.info("SimpleMockupService initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize SimpleMockupService: {e}")
            raise
    
    async def _register_generators(self, registry: MockupRegistry):
        """Register all available mockup generators"""
        try:
            # Import and register generators from existing modules
            from .mockup.generators.apparel_generators import (
                ShirtMockupGenerator, HoodieMockupGenerator, SweatshirtMockupGenerator
            )
            from .mockup.generators.accessory_generators import (
                PhoneCaseMockupGenerator, PinbackButtonGenerator,
                NotebookMockupGenerator, MugMockupGenerator, MagnetMockupGenerator,
                CoastersMockupGenerator, ToteBagMockupGenerator
            )
            from .mockup.generators.print_generators import (
                BusinessCardMockupGenerator, InstantFilmMockupGenerator,
                ATCProductDisplayGenerator, ATCCollectionGenerator, PosterMockupGenerator
            )
            from .mockup.generators.playmat_generators import (
                PlaymatProductShowcaseGenerator, PlaymatLifestyleGenerator
            )
            from .mockup.generators.general_generator import GeneralProductGenerator
            
            # Create generator instances with editing service
            generators = [
                ShirtMockupGenerator(self.editing_service),
                HoodieMockupGenerator(self.editing_service),
                SweatshirtMockupGenerator(self.editing_service),
                PhoneCaseMockupGenerator(self.editing_service),
                PinbackButtonGenerator(self.editing_service),
                NotebookMockupGenerator(self.editing_service),
                MugMockupGenerator(self.editing_service),
                MagnetMockupGenerator(self.editing_service),
                CoastersMockupGenerator(self.editing_service),
                ToteBagMockupGenerator(self.editing_service),
                BusinessCardMockupGenerator(self.editing_service),
                InstantFilmMockupGenerator(self.editing_service),
                PosterMockupGenerator(self.editing_service),
                ATCProductDisplayGenerator(self.editing_service),
                ATCCollectionGenerator(self.editing_service),
                PlaymatProductShowcaseGenerator(self.editing_service),
                PlaymatLifestyleGenerator(self.editing_service),
                GeneralProductGenerator(self.editing_service)
            ]
            
            # Register each generator
            for generator in generators:
                registry.register_generator(generator)
                logger.info(f"Registered generator: {generator.get_generator_id()}")
            
            logger.info(f"Registered {len(generators)} mockup generators")
            
        except Exception as e:
            logger.error(f"Failed to register generators: {e}")
            # Try to register at least the general generator
            try:
                from .mockup.generators.general_generator import GeneralProductGenerator
                generator = GeneralProductGenerator(self.editing_service)
                registry.register_generator(generator)
                logger.info("Registered fallback general generator")
            except Exception as fallback_error:
                logger.error(f"Failed to register fallback generator: {fallback_error}")
                raise
    
    async def generate_mockup(
        self,
        image_bytes: bytes,
        product_category: str,
        user_prompt: str,
        user_id: int,
        user_name: str,
        aspect_ratio: str = "1:1"
    ) -> Dict[str, Any]:
        """
        Generate a product mockup
        
        Args:
            image_bytes: Original image data
            product_category: Product type (shirt, hoodie, etc.)
            user_prompt: Original user prompt
            user_id: User ID
            user_name: User name
            aspect_ratio: Desired aspect ratio
            
        Returns:
            Dictionary with success status and result data
        """
        if not self._initialized:
            await self.initialize()
        
        try:
            # Convert string values to enums
            try:
                category_enum = MockupCategory(product_category.lower())
            except ValueError:
                logger.error(f"Unsupported product category: {product_category}")
                return {
                    'success': False,
                    'error_message': f"Unsupported product category: {product_category}"
                }
            
            try:
                aspect_ratio_enum = AspectRatio(aspect_ratio)
            except ValueError:
                # Use category-specific default aspect ratios
                category_defaults = {
                    MockupCategory.PLAYMAT: AspectRatio.RATIO_16_9,
                    MockupCategory.BUSINESS_CARD: AspectRatio.RATIO_16_9,
                    MockupCategory.POSTER: AspectRatio.RATIO_16_9,
                    MockupCategory.ATC: AspectRatio.RATIO_9_16,
                }
                default_ratio = category_defaults.get(category_enum, AspectRatio.RATIO_1_1)
                logger.warning(f"Unsupported aspect ratio {aspect_ratio}, using {default_ratio.value} for category {category_enum.value}")
                aspect_ratio_enum = default_ratio
            
            # Create user info object that matches validator expectations
            class SimpleUserInfo:
                def __init__(self, user_id: int, user_name: str):
                    self.user_id = user_id
                    self.user_name = user_name
            
            user_info_obj = SimpleUserInfo(user_id, user_name)
            
            # Create a simple context object that matches the interface
            class SimpleContext:
                def __init__(self, image_bytes, prompt, user_info, aspect_ratio, category):
                    self._base_image_bytes = image_bytes
                    self._original_prompt = prompt
                    self._user_info = user_info
                    self._aspect_ratio = aspect_ratio
                    self._category = category
                    self._metadata = {}
                
                @property
                def base_image_bytes(self) -> bytes:
                    return self._base_image_bytes
                
                @property
                def original_prompt(self) -> str:
                    return self._original_prompt
                
                @property
                def user_info(self):
                    return self._user_info
                
                @property
                def aspect_ratio(self):
                    return self._aspect_ratio
                
                @property
                def category(self):
                    return self._category
                
                @property
                def metadata(self) -> dict:
                    return self._metadata
            
            context = SimpleContext(
                image_bytes=image_bytes,
                prompt=user_prompt,
                user_info=user_info_obj,
                aspect_ratio=aspect_ratio_enum,
                category=category_enum
            )
            
            # Generate the mockup
            result = await self.orchestrator.orchestrate_mockup(context)
            
            # Return standardized response
            return {
                'success': result.success,
                'image_bytes': result.image_bytes,
                'error_message': result.error_message,
                'metadata': result.metadata,
                'generator_id': result.generator_id,
                'processing_time': result.processing_time
            }
            
        except Exception as e:
            logger.error(f"Failed to generate mockup: {e}")
            return {
                'success': False,
                'error_message': str(e)
            }
    
    def get_supported_categories(self) -> list:
        """Get list of supported product categories"""
        return [category.value for category in MockupCategory]
    
    def get_supported_aspect_ratios(self) -> list:
        """Get list of supported aspect ratios"""
        return [ratio.value for ratio in AspectRatio]