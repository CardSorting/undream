"""
Mockup System Strategies - SOLID Principle: Open/Closed Principle
Strategy pattern implementation for different mockup generation approaches
"""

import logging
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod

from .interfaces import MockupStrategyInterface, MockupContextInterface
from .models import MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class MockupStrategyManager:
    """
    Manager for mockup strategies - SOLID: Open/Closed Principle
    Allows adding new strategies without modifying existing code
    """
    
    def __init__(self):
        self._strategies: Dict[str, MockupStrategyInterface] = {}
        self._category_strategies: Dict[MockupCategory, List[MockupStrategyInterface]] = {}
        self._default_strategy: Optional[MockupStrategyInterface] = None
        
        logger.info("MockupStrategyManager initialized")
    
    def register_strategy(self, strategy: MockupStrategyInterface):
        """Register a new strategy"""
        strategy_name = strategy.get_strategy_name()
        
        if strategy_name in self._strategies:
            logger.warning(f"Strategy {strategy_name} already registered, replacing")
        
        self._strategies[strategy_name] = strategy
        logger.info(f"Registered strategy: {strategy_name}")
    
    def unregister_strategy(self, strategy_name: str):
        """Unregister a strategy"""
        if strategy_name in self._strategies:
            del self._strategies[strategy_name]
            logger.info(f"Unregistered strategy: {strategy_name}")
        else:
            logger.warning(f"Strategy {strategy_name} not found for unregistration")
    
    def set_default_strategy(self, strategy: MockupStrategyInterface):
        """Set default strategy for fallback"""
        self._default_strategy = strategy
        logger.info(f"Set default strategy: {strategy.get_strategy_name()}")
    
    def get_strategy(self, strategy_name: str) -> Optional[MockupStrategyInterface]:
        """Get strategy by name"""
        return self._strategies.get(strategy_name)
    
    def get_best_strategy(self, context: MockupContextInterface) -> Optional[MockupStrategyInterface]:
        """Get best strategy for context"""
        candidates = []
        
        # Find applicable strategies
        for strategy in self._strategies.values():
            if strategy.is_applicable(context):
                candidates.append(strategy)
        
        if not candidates:
            logger.warning(f"No applicable strategies found for context")
            return self._default_strategy
        
        # For now, return the first applicable strategy
        # In a more complex implementation, you might have priority-based selection
        best_strategy = candidates[0]
        logger.debug(f"Selected strategy: {best_strategy.get_strategy_name()}")
        
        return best_strategy
    
    async def execute_strategy(self, context: MockupContextInterface, 
                             strategy_name: Optional[str] = None) -> MockupResult:
        """Execute strategy for context"""
        if strategy_name:
            strategy = self.get_strategy(strategy_name)
            if not strategy:
                raise ValueError(f"Strategy {strategy_name} not found")
        else:
            strategy = self.get_best_strategy(context)
            if not strategy:
                raise ValueError("No applicable strategy found")
        
        logger.info(f"Executing strategy: {strategy.get_strategy_name()}")
        return await strategy.execute_strategy(context)
    
    def get_strategy_info(self) -> Dict[str, Any]:
        """Get information about registered strategies"""
        strategy_info = {}
        
        for name, strategy in self._strategies.items():
            strategy_info[name] = {
                'name': strategy.get_strategy_name(),
                'class': strategy.__class__.__name__
            }
        
        return {
            'total_strategies': len(self._strategies),
            'default_strategy': self._default_strategy.get_strategy_name() if self._default_strategy else None,
            'strategies': strategy_info
        }


class BaseProductMockupStrategy(MockupStrategyInterface):
    """Base strategy for product-specific mockup generation"""
    
    def __init__(self, editing_service, supported_categories: List[MockupCategory]):
        self.editing_service = editing_service
        self.supported_categories = supported_categories
    
    @abstractmethod
    async def execute_strategy(self, context: MockupContextInterface) -> MockupResult:
        """Execute the mockup strategy"""
        pass
    
    @abstractmethod
    def get_strategy_name(self) -> str:
        """Get strategy name"""
        pass
    
    def is_applicable(self, context: MockupContextInterface) -> bool:
        """Check if strategy is applicable to context"""
        return context.category in self.supported_categories
    
    async def _execute_with_flux_kontext(self, prompt: str, context: MockupContextInterface) -> MockupResult:
        """Execute image editing with FLUX.1 Kontext"""
        try:
            start_time = logger.info(f"Executing FLUX.1 Kontext with prompt: {prompt[:100]}...")
            
            # Execute the editing
            result = await self.editing_service.edit_image_with_reference(
                base_image_bytes=context.base_image_bytes,
                edit_instruction=prompt
            )
            
            if result and 'image_bytes' in result:
                return MockupResult.success_result(
                    job_id="",  # Will be set by caller
                    image_bytes=result['image_bytes'],
                    generator_id=self.get_strategy_name(),
                    metadata=result.get('metadata', {})
                )
            else:
                return MockupResult.failure_result(
                    job_id="",
                    error_message="FLUX.1 Kontext editing failed: no image returned"
                )
                
        except Exception as e:
            error_msg = f"FLUX.1 Kontext editing failed: {str(e)}"
            logger.error(error_msg)
            return MockupResult.failure_result(job_id="", error_message=error_msg)


class PlaymatMockupStrategy(BaseProductMockupStrategy):
    """Strategy for playmat mockup generation"""
    
    def __init__(self, editing_service):
        super().__init__(editing_service, [MockupCategory.PLAYMAT])
    
    async def execute_strategy(self, context: MockupContextInterface) -> MockupResult:
        """Execute playmat mockup strategy"""
        if context.aspect_ratio == AspectRatio.WIDESCREEN:
            prompt = (
                f"Transform this artwork into a professional gaming playmat mockup "
                f"showing it on a wooden gaming table with dice, cards, and gaming accessories. "
                f"Studio lighting, product photography style, clean composition."
            )
        else:
            prompt = (
                f"Transform this artwork into a lifestyle photo showing gamers using this playmat "
                f"during an intense gaming session. Atmospheric gaming room lighting, "
                f"engaging gameplay scene with hands reaching for cards over the playmat."
            )
        
        return await self._execute_with_flux_kontext(prompt, context)
    
    def get_strategy_name(self) -> str:
        return "playmat_mockup_strategy"


class ApparelMockupStrategy(BaseProductMockupStrategy):
    """Strategy for apparel mockup generation"""
    
    def __init__(self, editing_service):
        super().__init__(editing_service, [MockupCategory.SHIRT, MockupCategory.HOODIE, MockupCategory.SWEATSHIRT])
    
    async def execute_strategy(self, context: MockupContextInterface) -> MockupResult:
        """Execute apparel mockup strategy"""
        if context.category == MockupCategory.SHIRT:
            prompt = (
                f"Transform this artwork into a t-shirt mockup showing it printed on a "
                f"high-quality cotton t-shirt. Clean apparel photography with good lighting, "
                f"showing the design prominently on the chest area."
            )
        elif context.category == MockupCategory.HOODIE:
            prompt = (
                f"Transform this artwork into a hoodie mockup showing it printed on a "
                f"comfortable pullover hoodie. Urban streetwear style presentation, "
                f"with the design on the front and hood detail visible."
            )
        else:  # SWEATSHIRT
            prompt = (
                f"Transform this artwork into a sweatshirt mockup showing it printed on a "
                f"comfortable fleece sweatshirt. Cozy casual wear presentation, "
                f"with soft fabric texture and design prominently displayed."
            )
        
        return await self._execute_with_flux_kontext(prompt, context)
    
    def get_strategy_name(self) -> str:
        return "apparel_mockup_strategy"


class AccessoryMockupStrategy(BaseProductMockupStrategy):
    """Strategy for accessory mockup generation"""
    
    def __init__(self, editing_service):
        super().__init__(editing_service, [
            MockupCategory.PHONE_CASE, MockupCategory.PINBACK_BUTTON, 
            MockupCategory.NOTEBOOK, MockupCategory.MUG
        ])
    
    async def execute_strategy(self, context: MockupContextInterface) -> MockupResult:
        """Execute accessory mockup strategy"""
        prompts = {
            MockupCategory.PHONE_CASE: (
                f"Transform this artwork into a phone case mockup showing it printed on a "
                f"premium protective phone case. Tech accessory photography style, "
                f"emphasizing durability and design clarity."
            ),
            MockupCategory.PINBACK_BUTTON: (
                f"Transform this artwork into a pinback button mockup showing it as a "
                f"collectible button badge. Close-up product photography with good lighting, "
                f"showing the glossy finish and pin mechanism."
            ),
            MockupCategory.NOTEBOOK: (
                f"Transform this artwork into a notebook cover mockup showing it on a "
                f"premium journal or sketchbook. Stationery photography style, "
                f"clean desk setting with good lighting."
            ),
            MockupCategory.MUG: (
                f"Transform this artwork into a coffee mug mockup showing it printed on a "
                f"ceramic mug. Lifestyle setting with steam rising from hot coffee, "
                f"cozy atmosphere with warm lighting."
            )
        }
        
        prompt = prompts.get(context.category, 
                           f"Transform this artwork into a product mockup with professional presentation.")
        
        return await self._execute_with_flux_kontext(prompt, context)
    
    def get_strategy_name(self) -> str:
        return "accessory_mockup_strategy"


class PrintMockupStrategy(BaseProductMockupStrategy):
    """Strategy for print product mockup generation"""
    
    def __init__(self, editing_service):
        super().__init__(editing_service, [
            MockupCategory.POSTER, MockupCategory.CANVAS, MockupCategory.BUSINESS_CARD, 
            MockupCategory.INSTANT_FILM, MockupCategory.ATC
        ])
    
    async def execute_strategy(self, context: MockupContextInterface) -> MockupResult:
        """Execute print mockup strategy"""
        prompts = {
            MockupCategory.POSTER: (
                f"Transform this artwork into a framed poster mockup hanging on a wall. "
                f"Gallery-style presentation with good lighting, showing the artwork "
                f"in an elegant frame against a neutral wall."
            ),
            MockupCategory.CANVAS: (
                f"Transform this artwork into a canvas print mockup displayed in a "
                f"modern gallery or home setting. Museum-quality presentation, "
                f"emphasizing texture and professional mounting."
            ),
            MockupCategory.BUSINESS_CARD: (
                f"Transform this artwork into a business card mockup showing it printed "
                f"on premium cardstock. Professional desk arrangement with good lighting, "
                f"emphasizing print quality and paper texture."
            ),
            MockupCategory.INSTANT_FILM: (
                f"Transform this artwork into a vintage instant film print mockup with "
                f"classic Polaroid styling. Nostalgic presentation on a wooden surface "
                f"or in someone's hands with warm, vintage lighting."
            ),
            MockupCategory.ATC: (
                f"Transform this artwork into an Artist Trading Card mockup showing it "
                f"as a collectible art card. Clean product photography emphasizing "
                f"the compact size and artistic quality."
            )
        }
        
        prompt = prompts.get(context.category,
                           f"Transform this artwork into a high-quality print mockup.")
        
        return await self._execute_with_flux_kontext(prompt, context)
    
    def get_strategy_name(self) -> str:
        return "print_mockup_strategy"


class GeneralMockupStrategy(BaseProductMockupStrategy):
    """Fallback strategy for general mockup generation"""
    
    def __init__(self, editing_service):
        super().__init__(editing_service, [MockupCategory.GENERAL])
    
    async def execute_strategy(self, context: MockupContextInterface) -> MockupResult:
        """Execute general mockup strategy"""
        prompt = (
            f"Transform this artwork into a clean product mockup with professional presentation. "
            f"Studio lighting, neutral background, suitable for general product photography."
        )
        
        return await self._execute_with_flux_kontext(prompt, context)
    
    def get_strategy_name(self) -> str:
        return "general_mockup_strategy"
    
    def is_applicable(self, context: MockupContextInterface) -> bool:
        """General strategy is applicable to any context as fallback"""
        return True


def create_default_strategy_manager(editing_service) -> MockupStrategyManager:
    """Create strategy manager with default strategies"""
    manager = MockupStrategyManager()
    
    # Register all strategies
    strategies = [
        PlaymatMockupStrategy(editing_service),
        ApparelMockupStrategy(editing_service),
        AccessoryMockupStrategy(editing_service),
        PrintMockupStrategy(editing_service),
        GeneralMockupStrategy(editing_service)
    ]
    
    for strategy in strategies:
        manager.register_strategy(strategy)
    
    # Set general strategy as default fallback
    manager.set_default_strategy(strategies[-1])  # GeneralMockupStrategy
    
    logger.info(f"Created strategy manager with {len(strategies)} strategies")
    return manager