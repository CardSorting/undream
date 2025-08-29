"""
Mockup Registry - SOLID Principle Implementation
Centralized registry for managing mockup generators with dependency inversion
"""

import logging
from typing import Dict, List, Optional, Any
from collections import defaultdict

from .interfaces import MockupRegistryInterface, MockupGeneratorInterface, MockupContextInterface
from .models import MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class MockupRegistry(MockupRegistryInterface):
    """
    Central registry for mockup generators - SOLID: Dependency Inversion
    Manages generator registration, discovery, and selection
    """
    
    def __init__(self):
        self._generators: Dict[str, MockupGeneratorInterface] = {}
        self._category_generators: Dict[MockupCategory, List[MockupGeneratorInterface]] = defaultdict(list)
        self._aspect_ratio_generators: Dict[AspectRatio, List[MockupGeneratorInterface]] = defaultdict(list)
        self._generator_priorities: Dict[str, int] = {}
        
        logger.info("MockupRegistry initialized")
    
    def register_generator(self, generator: MockupGeneratorInterface) -> None:
        """Register a mockup generator - SOLID: Open/Closed Principle"""
        generator_id = generator.get_generator_id()
        
        if generator_id in self._generators:
            logger.warning(f"Generator {generator_id} already registered, replacing")
        
        # Register generator
        self._generators[generator_id] = generator
        self._generator_priorities[generator_id] = generator.get_priority()
        
        # Register by categories
        for category in generator.get_supported_categories():
            if generator not in self._category_generators[category]:
                self._category_generators[category].append(generator)
        
        # Register by aspect ratios
        for aspect_ratio in generator.get_supported_aspect_ratios():
            if generator not in self._aspect_ratio_generators[aspect_ratio]:
                self._aspect_ratio_generators[aspect_ratio].append(generator)
        
        # Sort generators by priority
        self._sort_generators_by_priority()
        
        logger.info(f"Registered generator: {generator_id} ({generator.get_display_name()})")
    
    def register(self, generator: MockupGeneratorInterface) -> None:
        """Alias for register_generator to maintain interface compatibility"""
        self.register_generator(generator)
    
    def unregister_generator(self, generator_id: str) -> None:
        """Unregister a mockup generator"""
        if generator_id not in self._generators:
            logger.warning(f"Generator {generator_id} not found for unregistration")
            return
        
        generator = self._generators[generator_id]
        
        # Remove from main registry
        del self._generators[generator_id]
        del self._generator_priorities[generator_id]
        
        # Remove from category mappings
        for category in generator.get_supported_categories():
            if generator in self._category_generators[category]:
                self._category_generators[category].remove(generator)
        
        # Remove from aspect ratio mappings
        for aspect_ratio in generator.get_supported_aspect_ratios():
            if generator in self._aspect_ratio_generators[aspect_ratio]:
                self._aspect_ratio_generators[aspect_ratio].remove(generator)
        
        logger.info(f"Unregistered generator: {generator_id}")
    
    def get_generator(self, generator_id: str) -> Optional[MockupGeneratorInterface]:
        """Get generator by ID"""
        return self._generators.get(generator_id)
    
    def get_generators_for_category(self, category: MockupCategory) -> List[MockupGeneratorInterface]:
        """Get all generators for specific category"""
        return self._category_generators[category].copy()
    
    def get_generators_for_aspect_ratio(self, aspect_ratio: AspectRatio) -> List[MockupGeneratorInterface]:
        """Get all generators for specific aspect ratio"""
        return self._aspect_ratio_generators[aspect_ratio].copy()
    
    def get_best_generator(self, context: MockupContextInterface) -> Optional[MockupGeneratorInterface]:
        """
        Get best generator for context - SOLID: Single Responsibility
        Uses priority-based selection with capability checking
        """
        candidates = []
        
        # Get generators that support the category
        category_generators = self.get_generators_for_category(context.category)
        
        # Filter by aspect ratio support
        aspect_ratio_generators = self.get_generators_for_aspect_ratio(context.aspect_ratio)
        
        # Find intersection - generators that support both category and aspect ratio
        compatible_generators = [g for g in category_generators if g in aspect_ratio_generators]
        
        # Further filter by generator's own capability check
        for generator in compatible_generators:
            try:
                if generator.can_handle(context):
                    candidates.append(generator)
            except Exception as e:
                logger.warning(f"Generator {generator.get_generator_id()} capability check failed: {e}")
        
        if not candidates:
            logger.warning(f"No compatible generators found for category {context.category} and aspect ratio {context.aspect_ratio}")
            return None
        
        # Sort by priority (lower number = higher priority)
        candidates.sort(key=lambda g: g.get_priority())
        
        best_generator = candidates[0]
        logger.debug(f"Selected generator {best_generator.get_generator_id()} for context")
        
        return best_generator
    
    def get_all_generators(self) -> List[MockupGeneratorInterface]:
        """Get all registered generators"""
        return list(self._generators.values())
    
    def get_generator_count(self) -> int:
        """Get total number of registered generators"""
        return len(self._generators)
    
    def get_categories_count(self) -> int:
        """Get number of supported categories"""
        return len([cat for cat in self._category_generators if self._category_generators[cat]])
    
    def get_aspect_ratios_count(self) -> int:
        """Get number of supported aspect ratios"""
        return len([ar for ar in self._aspect_ratio_generators if self._aspect_ratio_generators[ar]])
    
    def get_registry_info(self) -> Dict[str, Any]:
        """Get comprehensive registry information"""
        category_stats = {}
        for category, generators in self._category_generators.items():
            if generators:
                category_stats[category.value] = {
                    'generator_count': len(generators),
                    'generator_ids': [g.get_generator_id() for g in generators]
                }
        
        aspect_ratio_stats = {}
        for aspect_ratio, generators in self._aspect_ratio_generators.items():
            if generators:
                aspect_ratio_stats[aspect_ratio.value] = {
                    'generator_count': len(generators),
                    'generator_ids': [g.get_generator_id() for g in generators]
                }
        
        generator_details = {}
        for generator_id, generator in self._generators.items():
            generator_details[generator_id] = {
                'display_name': generator.get_display_name(),
                'priority': generator.get_priority(),
                'supported_categories': [cat.value for cat in generator.get_supported_categories()],
                'supported_aspect_ratios': [ar.value for ar in generator.get_supported_aspect_ratios()]
            }
        
        return {
            'total_generators': self.get_generator_count(),
            'supported_categories': self.get_categories_count(),
            'supported_aspect_ratios': self.get_aspect_ratios_count(),
            'category_statistics': category_stats,
            'aspect_ratio_statistics': aspect_ratio_stats,
            'generator_details': generator_details
        }
    
    def _sort_generators_by_priority(self):
        """Sort generators in all collections by priority"""
        # Sort category generators
        for category in self._category_generators:
            self._category_generators[category].sort(key=lambda g: g.get_priority())
        
        # Sort aspect ratio generators
        for aspect_ratio in self._aspect_ratio_generators:
            self._aspect_ratio_generators[aspect_ratio].sort(key=lambda g: g.get_priority())
    
    def clear_registry(self):
        """Clear all registered generators - useful for testing"""
        self._generators.clear()
        self._category_generators.clear()
        self._aspect_ratio_generators.clear()
        self._generator_priorities.clear()
        logger.info("Registry cleared")
    
    def validate_registry(self) -> List[str]:
        """Validate registry state and return any issues"""
        issues = []
        
        # Check for generators without categories
        for generator_id, generator in self._generators.items():
            if not generator.get_supported_categories():
                issues.append(f"Generator {generator_id} has no supported categories")
            
            if not generator.get_supported_aspect_ratios():
                issues.append(f"Generator {generator_id} has no supported aspect ratios")
        
        # Check for category coverage
        if not self._category_generators:
            issues.append("No generators registered for any categories")
        
        # Check for aspect ratio coverage
        if not self._aspect_ratio_generators:
            issues.append("No generators registered for any aspect ratios")
        
        return issues