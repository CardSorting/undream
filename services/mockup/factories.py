"""
Mockup System Factories - SOLID Principle Implementation
Factory classes for creating mockup system components
"""

import logging
from typing import List, Optional

from .models import MockupConfiguration
from .core import MockupOrchestrator, MockupExecutor
from .registry import MockupRegistry
# MockupQueue is now handled by the unified job queue system
from .validators import MockupValidator
from .processors import MockupImageProcessor, MockupMetadataProcessor
from .interfaces import MockupGeneratorInterface

logger = logging.getLogger(__name__)


class MockupSystemFactory:
    """
    Factory for creating complete mockup system instances
    SOLID: Single Responsibility for system creation
    """
    
    def create(self, 
               editing_service,
               generators: List[MockupGeneratorInterface],
               config: Optional[MockupConfiguration] = None) -> MockupOrchestrator:
        """
        Create a complete mockup system with all components
        
        Args:
            editing_service: Image editing service
            generators: List of mockup generators to register
            config: System configuration (optional)
            
        Returns:
            Configured MockupOrchestrator ready for use
        """
        try:
            # Use default config if none provided
            if config is None:
                config = MockupConfiguration()
            
            # Create core components
            registry = MockupRegistry()
            validator = MockupValidator()
            # Queue creation is now handled by the unified job queue system
            # queue = MockupQueue(
            #     max_size=1000,
            #     max_concurrent=config.max_concurrent_jobs
            # )
            executor = MockupExecutor(
                registry=registry,
                validator=validator
            )
            
            # Create orchestrator
            orchestrator = MockupOrchestrator(
                registry=registry,
                executor=executor,
                validator=validator,
                config=config
            )
            
            # Register all generators
            for generator in generators:
                registry.register_generator(generator)
            
            logger.info(f"MockupSystemFactory created system with {len(generators)} generators")
            return orchestrator
            
        except Exception as e:
            logger.error(f"Failed to create mockup system: {str(e)}")
            raise


class MockupGeneratorFactory:
    """
    Factory for creating mockup generators
    SOLID: Single Responsibility for generator creation
    """
    
    @staticmethod
    def create_all_generators(editing_service) -> List[MockupGeneratorInterface]:
        """Create all available mockup generators"""
        from .generators import (
            # Playmat generators
            PlaymatProductShowcaseGenerator, PlaymatLifestyleGenerator,
            
            # Apparel generators
            ShirtMockupGenerator, HoodieMockupGenerator, SweatshirtMockupGenerator,
            
            # Accessory generators
            PhoneCaseMockupGenerator, PinbackButtonGenerator,
            NotebookMockupGenerator, MugMockupGenerator,
            
            # Print generators
            PosterFramedGenerator, CanvasGalleryGenerator, BusinessCardMockupGenerator,
            InstantFilmMockupGenerator, ATCProductDisplayGenerator, ATCCollectionGenerator,
            
            # General fallback
            GeneralProductGenerator
        )
        
        generators = [
            # Gaming products
            PlaymatProductShowcaseGenerator(editing_service, priority=1),
            PlaymatLifestyleGenerator(editing_service, priority=2),
            ATCProductDisplayGenerator(editing_service, priority=1),
            ATCCollectionGenerator(editing_service, priority=2),
            
            # Apparel
            ShirtMockupGenerator(editing_service, priority=1),
            HoodieMockupGenerator(editing_service, priority=1),
            SweatshirtMockupGenerator(editing_service, priority=1),
            
            # Accessories
            PhoneCaseMockupGenerator(editing_service, priority=1),
            PinbackButtonGenerator(editing_service, priority=1),
            NotebookMockupGenerator(editing_service, priority=1),
            MugMockupGenerator(editing_service, priority=1),
            
            # Print products
            PosterFramedGenerator(editing_service, priority=1),
            CanvasGalleryGenerator(editing_service, priority=1),
            BusinessCardMockupGenerator(editing_service, priority=1),
            InstantFilmMockupGenerator(editing_service, priority=1),
            
            # General fallback (lowest priority)
            GeneralProductGenerator(editing_service, priority=10)
        ]
        
        logger.info(f"MockupGeneratorFactory created {len(generators)} generators")
        return generators
    
    @staticmethod
    def create_category_generators(editing_service, categories: List[str]) -> List[MockupGeneratorInterface]:
        """Create generators for specific categories only"""
        all_generators = MockupGeneratorFactory.create_all_generators(editing_service)
        
        # Filter generators by category
        filtered_generators = []
        for generator in all_generators:
            generator_categories = [cat.value for cat in generator.get_supported_categories()]
            if any(cat in categories for cat in generator_categories):
                filtered_generators.append(generator)
        
        logger.info(f"MockupGeneratorFactory created {len(filtered_generators)} generators for categories: {categories}")
        return filtered_generators


class MockupConfigurationFactory:
    """
    Factory for creating mockup system configurations
    SOLID: Single Responsibility for configuration creation
    """
    
    @staticmethod
    def create_default_config() -> MockupConfiguration:
        """Create default system configuration"""
        return MockupConfiguration()
    
    @staticmethod
    def create_high_performance_config() -> MockupConfiguration:
        """Create configuration optimized for high performance"""
        return MockupConfiguration(
            max_concurrent_jobs=5,
            job_timeout_seconds=180,
            max_retries=2,
            enable_metrics=True
        )
    
    @staticmethod
    def create_low_resource_config() -> MockupConfiguration:
        """Create configuration for low resource environments"""
        return MockupConfiguration(
            max_concurrent_jobs=1,
            job_timeout_seconds=600,
            max_retries=5,
            enable_metrics=False
        )
    
    @staticmethod
    def create_development_config() -> MockupConfiguration:
        """Create configuration for development environments"""
        return MockupConfiguration(
            max_concurrent_jobs=2,
            job_timeout_seconds=300,
            max_retries=3,
            enable_metrics=True
        )