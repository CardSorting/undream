"""
Extensible Product Factory - Strategy Pattern Implementation
Uses specialized product factories for easy extensibility
"""
import logging
from typing import Dict, Any, List, Optional, Type
from .product_types.base_product import BaseProductFactory
from .product_types.playmat_factory import PlaymatFactory
from .product_types.atc_factory import ATCFactory
from .product_types.shirt_factory import ShirtFactory
from .product_types.sticker_factory import StickerFactory

logger = logging.getLogger(__name__)

class ExtensibleProductFactory:
    """
    Main product factory using Strategy Pattern for extensibility
    Easily add new product types by registering new factory classes
    """
    
    def __init__(self):
        """Initialize extensible product factory with registered product types"""
        self._product_factories: Dict[str, BaseProductFactory] = {}
        self._aspect_ratio_mappings: Dict[str, str] = {}
        
        # Register default product types
        self._register_default_factories()
    
    def _register_default_factories(self):
        """Register core product factory implementations (focused scope)"""
        # Register core product types only
        playmat_factory = PlaymatFactory()
        self.register_product_factory("playmat", playmat_factory)
        
        atc_factory = ATCFactory()
        self.register_product_factory("atc", atc_factory)
        
        shirt_factory = ShirtFactory()
        self.register_product_factory("shirt", shirt_factory)
        
        sticker_factory = StickerFactory()
        self.register_product_factory("sticker", sticker_factory)
        
        # Set up focused aspect ratio mappings for core product types
        self._aspect_ratio_mappings = {
            "16:9": "playmat",  # Widescreen for gaming playmats
            "1:1": "shirt",     # Square for apparel/shirts
            "9:16": "atc",      # Portrait for Artist Trading Cards
            "4:3": "sticker",   # Classic ratio for stickers
            "3:4": "atc"        # Portrait variation for ATCs
        }
        
        # Enhanced aspect ratio to multiple products mapping (focused)
        self._aspect_ratio_product_groups = {
            "16:9": ["playmat", "sticker"],        # Widescreen products
            "1:1": ["shirt", "sticker"],           # Square products
            "9:16": ["atc"],                       # Portrait products - ATC priority
            "4:3": ["sticker", "playmat"],         # Classic products
            "3:4": ["atc"]                         # Portrait variation - ATC priority
        }
        
        # Set up category aliases for button mappings (focused)
        self._category_aliases = {
            "shirt": "shirt",
            "sticker": "sticker",
            "atc": "atc",
            "playmat": "playmat",
            "trading_card": "atc",  # Alternative name for ATC
            "card": "atc"           # Short name for ATC
        }
        
        logger.info("Registered 4 core product factories: playmat, atc, shirt, sticker")
        logger.info(f"Core aspect ratio mappings: 16:9->playmat, 1:1->shirt, 9:16->atc, 4:3->sticker, 3:4->atc")
    
    def register_product_factory(self, product_type: str, factory: BaseProductFactory):
        """
        Register a new product factory for extensibility
        
        Args:
            product_type: Unique product type key
            factory: Product factory instance
        """
        if not isinstance(factory, BaseProductFactory):
            raise ValueError(f"Factory must inherit from BaseProductFactory")
        
        self._product_factories[product_type] = factory
        logger.info(f"Registered product factory: {product_type}")
    
    def register_aspect_ratio_mapping(self, aspect_ratio: str, product_type: str):
        """
        Register aspect ratio to product type mapping
        
        Args:
            aspect_ratio: Image aspect ratio (e.g., "16:9")
            product_type: Product type key
        """
        if product_type not in self._product_factories:
            raise ValueError(f"Product type {product_type} not registered")
        
        self._aspect_ratio_mappings[aspect_ratio] = product_type
        logger.info(f"Mapped aspect ratio {aspect_ratio} to {product_type}")
    
    def create_product_data(self, 
                           product_type: str,
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None,
                           discord_username: Optional[str] = None) -> Dict[str, Any]:
        """
        Create product data using appropriate specialized factory
        
        Args:
            product_type: Type of product to create
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            description: Product description
            tags: Product tags
            images_data: Optional image data
            enhanced_metadata: Optional enhanced metadata
            
        Returns:
            WooCommerce product data dictionary
            
        Raises:
            ValueError: If product type is not registered
        """
        if product_type not in self._product_factories:
            available_types = list(self._product_factories.keys())
            raise ValueError(f"Unknown product type: {product_type}. Available: {available_types}")
        
        factory = self._product_factories[product_type]
        
        return factory.create_product_data(
            prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            description=description,
            tags=tags,
            images_data=images_data,
            enhanced_metadata=enhanced_metadata,
            discord_username=discord_username
        )
    
    def determine_product_type(self, aspect_ratio: str) -> str:
        """
        Determine product type based on aspect ratio
        
        Args:
            aspect_ratio: Image aspect ratio
            
        Returns:
            Product type key
            
        Raises:
            ValueError: If aspect ratio is not mapped
        """
        if aspect_ratio not in self._aspect_ratio_mappings:
            available_ratios = list(self._aspect_ratio_mappings.keys())
            logger.warning(f"Unmapped aspect ratio: {aspect_ratio}. Available: {available_ratios}")
            raise ValueError(f"Unmapped aspect ratio: {aspect_ratio}. Available: {available_ratios}")
        
        product_type = self._aspect_ratio_mappings[aspect_ratio]
        logger.info(f"Aspect ratio {aspect_ratio} mapped to product type: {product_type}")
        return product_type
    
    def get_products_for_aspect_ratio(self, aspect_ratio: str) -> List[str]:
        """
        Get all compatible product types for a specific aspect ratio
        
        Args:
            aspect_ratio: Image aspect ratio
            
        Returns:
            List of compatible product type keys
        """
        if aspect_ratio not in self._aspect_ratio_product_groups:
            # Fallback to single product mapping
            if aspect_ratio in self._aspect_ratio_mappings:
                return [self._aspect_ratio_mappings[aspect_ratio]]
            return []
        
        return self._aspect_ratio_product_groups[aspect_ratio]
    
    def get_supported_aspect_ratios(self) -> List[str]:
        """
        Get all supported aspect ratios
        
        Returns:
            List of supported aspect ratio strings
        """
        return list(self._aspect_ratio_product_groups.keys())
    
    def is_aspect_ratio_supported(self, aspect_ratio: str) -> bool:
        """
        Check if aspect ratio is supported
        
        Args:
            aspect_ratio: Image aspect ratio to check
            
        Returns:
            True if supported, False otherwise
        """
        return aspect_ratio in self._aspect_ratio_product_groups or aspect_ratio in self._aspect_ratio_mappings
    
    def get_product_filename(self, product_type: str, sku: str) -> str:
        """
        Get filename for product image using appropriate factory
        
        Args:
            product_type: Product type key
            sku: Product SKU
            
        Returns:
            Product filename
        """
        if product_type not in self._product_factories:
            raise ValueError(f"Unknown product type: {product_type}")
        
        factory = self._product_factories[product_type]
        return factory.get_product_filename(sku)
    
    def get_available_product_types(self) -> List[str]:
        """Get list of registered product types"""
        return list(self._product_factories.keys())
    
    def get_product_types_info(self) -> Dict[str, Dict[str, Any]]:
        """
        Get detailed information about all registered product types
        
        Returns:
            Dictionary with product type configurations
        """
        product_info = {}
        
        for product_type, factory in self._product_factories.items():
            config = factory.product_configuration
            product_info[product_type] = {
                "name": config.name,
                "price": config.price,
                "category": config.category,
                "sku_prefix": config.sku_prefix,
                "max_name_length": config.max_name_length,
                "stock_quantity": config.stock_quantity,
                "shipping_class": config.shipping_class
            }
        
        return product_info
    
    def validate_product_data(self, product_type: str, product_data: Dict[str, Any]) -> bool:
        """
        Validate product data using appropriate factory
        
        Args:
            product_type: Product type key
            product_data: Product data to validate
            
        Returns:
            True if valid, False otherwise
        """
        if product_type not in self._product_factories:
            return False
        
        factory = self._product_factories[product_type]
        return factory.validate_product_data(product_data)
    
    def add_custom_product_type(self, 
                               product_type: str,
                               factory_class: Type[BaseProductFactory],
                               aspect_ratios: Optional[List[str]] = None):
        """
        Convenience method to add a new custom product type
        
        Args:
            product_type: Unique product type key
            factory_class: Factory class that inherits from BaseProductFactory
            aspect_ratios: Optional list of aspect ratios to map to this product type
        """
        # Instantiate the factory
        factory = factory_class()
        
        # Register the factory
        self.register_product_factory(product_type, factory)
        
        # Register aspect ratio mappings if provided
        if aspect_ratios:
            for aspect_ratio in aspect_ratios:
                self.register_aspect_ratio_mapping(aspect_ratio, product_type)
        
        logger.info(f"Added custom product type: {product_type}")
    
    def force_atc_product_type(self) -> str:
        """
        Force product type to ATC regardless of aspect ratio
        Useful for explicit ATC product requests
        
        Returns:
            ATC product type key
        """
        logger.info("Forcing product type to ATC (Artist Trading Card)")
        return "atc"
    
    def map_button_category_to_product_type(self, button_category: str) -> Optional[str]:
        """
        Map product mockup button category to WooCommerce product type
        
        Args:
            button_category: Category from product mockup button (e.g., "phone_case", "pin")
            
        Returns:
            Mapped product type or None if not supported
        """
        # Handle direct mappings
        if button_category in self._product_factories:
            return button_category
        
        # Handle category aliases for button mappings
        if hasattr(self, '_category_aliases') and button_category in self._category_aliases:
            return self._category_aliases[button_category]
        
        # Additional common mappings for button interactions
        button_mappings = {
            "phone_case": "phone_case",
            "pin": "pinback_button", 
            "notebook": "notebook",
            "mug": "mug",
            "shirt": "shirt",
            "hoodie": "hoodie",
            "atc": "atc",
            "trading_card": "atc",
            "card": "atc"
        }
        
        mapped_type = button_mappings.get(button_category.lower())
        if mapped_type and mapped_type in self._product_factories:
            return mapped_type
        
        logger.warning(f"No product type mapping found for button category: {button_category}")
        return None
    
    def create_product_for_mockup_category(self, 
                                         mockup_category: str,
                                         prompt: str,
                                         user_name: str,
                                         user_id: int,
                                         description: str,
                                         tags: List[Dict[str, str]],
                                         images_data: Optional[List[Dict[str, Any]]] = None,
                                         enhanced_metadata: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        Create WooCommerce product for a specific mockup category
        
        Args:
            mockup_category: Category from product mockup generation
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            description: Product description
            tags: Product tags
            images_data: Optional image data
            enhanced_metadata: Optional enhanced metadata
            
        Returns:
            WooCommerce product data or None if mapping not found
        """
        product_type = self.map_button_category_to_product_type(mockup_category)
        if not product_type:
            return None
        
        return self.create_product_data(
            product_type=product_type,
            prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            description=description,
            tags=tags,
            images_data=images_data,
            enhanced_metadata=enhanced_metadata
        )
    
    def get_factory_statistics(self) -> Dict[str, Any]:
        """Get statistics about registered factories"""
        return {
            "total_product_types": len(self._product_factories),
            "registered_types": list(self._product_factories.keys()),
            "aspect_ratio_mappings": self._aspect_ratio_mappings.copy(),
            "category_aliases": getattr(self, '_category_aliases', {}),
            "factory_classes": {
                product_type: factory.__class__.__name__ 
                for product_type, factory in self._product_factories.items()
            }
        }