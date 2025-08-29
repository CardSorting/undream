"""
Product Category Mapping Service - SOLID compliant implementation
Maps mockup categories to appropriate WooCommerce product factories
Follows Single Responsibility Principle for category management
"""
import logging
from typing import Dict, Any, Optional, Type
from .product_types.base_product import BaseProductFactory
from .product_types.shirt_factory import ShirtFactory
from .product_types.hoodie_factory import HoodieFactory
from .product_types.phone_case_factory import PhoneCaseFactory
from .product_types.notebook_factory import NotebookFactory
from .product_types.mug_factory import MugFactory
from .product_types.pinback_button_factory import PinbackButtonFactory
from .product_types.sweatshirt_factory import SweatshirtFactory
from .product_types.playmat_factory import PlaymatFactory
from .product_types.atc_factory import ATCFactory
from .product_types.sticker_factory import StickerFactory
from .product_types.business_card_factory import BusinessCardFactory
from .product_types.instant_film_factory import InstantFilmFactory
from .product_types.magnet_factory import MagnetFactory
from .product_types.poster_factory import PosterFactory
from .product_types.tote_bag_factory import ToteBagFactory
from .product_types.coasters_factory import CoastersFactory

logger = logging.getLogger(__name__)

class ProductCategoryMappingService:
    """
    Service for mapping mockup categories to WooCommerce product factories
    Enables seamless integration between mockup generation and product creation
    """
    
    def __init__(self):
        """Initialize product category mapping service"""
        self._category_factory_map: Dict[str, Type[BaseProductFactory]] = {}
        self._factory_instances: Dict[str, BaseProductFactory] = {}
        self._register_default_mappings()
        logger.info("Product category mapping service initialized")
    
    def _register_default_mappings(self):
        """Register default category to factory mappings"""
        mappings = {
            # Apparel categories
            "shirt": ShirtFactory,
            "hoodie": HoodieFactory,
            "sweatshirt": SweatshirtFactory,
            
            # Accessories categories
            "phone_case": PhoneCaseFactory,
            "pinback_button": PinbackButtonFactory,
            
            # Stationery/Office categories
            "notebook": NotebookFactory,
            "mug": MugFactory,
            
            # Gaming/Art categories (existing)
            "playmat": PlaymatFactory,
            "atc": ATCFactory,
            
            # Specialty product categories
            "sticker": StickerFactory,
            "business_card": BusinessCardFactory,
            "instant_film": InstantFilmFactory,
            "magnet": MagnetFactory,
            "poster": PosterFactory,
            "tote_bag": ToteBagFactory,
            "coasters": CoastersFactory,
        }
        
        for category, factory_class in mappings.items():
            self.register_category_mapping(category, factory_class)
        
        logger.info(f"Registered {len(mappings)} default category mappings")
    
    def register_category_mapping(self, category: str, factory_class: Type[BaseProductFactory]):
        """
        Register a mapping between mockup category and product factory
        
        Args:
            category: Mockup category name (e.g., "shirt", "hoodie")
            factory_class: Product factory class
        """
        if not issubclass(factory_class, BaseProductFactory):
            raise ValueError(f"Factory class must inherit from BaseProductFactory")
        
        self._category_factory_map[category] = factory_class
        
        # Create factory instance for reuse
        if category not in self._factory_instances:
            self._factory_instances[category] = factory_class()
        
        logger.info(f"Registered category mapping: {category} -> {factory_class.__name__}")
    
    def get_factory_for_category(self, category: str) -> Optional[BaseProductFactory]:
        """
        Get product factory instance for a given category
        
        Args:
            category: Mockup category name
            
        Returns:
            Product factory instance or None if not found
        """
        if category not in self._factory_instances:
            logger.warning(f"No factory registered for category: {category}")
            return None
        
        return self._factory_instances[category]
    
    def create_product_for_category(self, 
                                   category: str,
                                   prompt: str,
                                   user_name: str,
                                   user_id: int,
                                   description: str,
                                   tags: list,
                                   images_data: Optional[list] = None,
                                   enhanced_metadata: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        Create WooCommerce product data for a specific category
        
        Args:
            category: Product category
            prompt: Original image prompt
                    user_name: User name
        user_id: User ID
            description: Product description
            tags: Product tags
            images_data: Optional image data
            enhanced_metadata: Optional enhanced metadata
            
        Returns:
            WooCommerce product data or None if factory not found
        """
        factory = self.get_factory_for_category(category)
        if not factory:
            return None
        
        try:
            product_data = factory.create_product_data(
                prompt=prompt,
                user_name=user_name,
                user_id=user_id,
                description=description,
                tags=tags,
                images_data=images_data,
                enhanced_metadata=enhanced_metadata
            )
            
            logger.info(f"Created {category} product for user {user_name}")
            return product_data
            
        except Exception as e:
            logger.error(f"Error creating {category} product: {e}")
            return None
    
    def get_supported_categories(self) -> list:
        """Get list of supported product categories"""
        return list(self._category_factory_map.keys())
    
    def get_category_info(self, category: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a product category
        
        Args:
            category: Category name
            
        Returns:
            Category information dictionary or None if not found
        """
        factory = self.get_factory_for_category(category)
        if not factory:
            return None
        
        config = factory.product_configuration
        return {
            "category": category,
            "product_name": config.name,
            "price": config.price,
            "woocommerce_category": config.category,
            "sku_prefix": config.sku_prefix,
            "stock_quantity": config.stock_quantity,
            "shipping_class": config.shipping_class,
            "factory_class": factory.__class__.__name__
        }
    
    def get_all_categories_info(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all registered categories"""
        categories_info = {}
        
        for category in self.get_supported_categories():
            category_info = self.get_category_info(category)
            if category_info:
                categories_info[category] = category_info
        
        return categories_info
    
    def validate_category(self, category: str) -> bool:
        """
        Validate if a category is supported
        
        Args:
            category: Category name to validate
            
        Returns:
            True if category is supported, False otherwise
        """
        return category in self._category_factory_map
    
    def map_mockup_to_product_category(self, mockup_category: str) -> Optional[str]:
        """
        Map mockup category to product category (handles naming variations)
        
        Args:
            mockup_category: Mockup category from button interaction
            
        Returns:
            Mapped product category or None if not supported
        """
        # Direct mapping for exact matches
        if mockup_category in self._category_factory_map:
            return mockup_category
        
        # Handle common variations and aliases
        category_aliases = {
            "phone_case": ["phone_case", "phonecase", "phone-case"],
            "pinback_button": ["pinback_button", "pin", "button", "pinback"],
            "notebook": ["notebook", "journal", "notepad"],
            "mug": ["mug", "coffee_mug", "cup"],
            "shirt": ["shirt", "t-shirt", "tshirt", "t_shirt"],
            "hoodie": ["hoodie", "hoody", "sweatshirt_hoodie"],
            "sweatshirt": ["sweatshirt", "sweater", "pullover"],
        }
        
        # Search for matches in aliases
        for category, aliases in category_aliases.items():
            if mockup_category.lower() in [alias.lower() for alias in aliases]:
                return category
        
        logger.warning(f"No mapping found for mockup category: {mockup_category}")
        return None
    
    def get_factory_statistics(self) -> Dict[str, Any]:
        """Get statistics about registered factories"""
        return {
            "total_categories": len(self._category_factory_map),
            "registered_categories": list(self._category_factory_map.keys()),
            "factory_classes": {
                category: factory_class.__name__ 
                for category, factory_class in self._category_factory_map.items()
            },
            "instance_count": len(self._factory_instances)
        }