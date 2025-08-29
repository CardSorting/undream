"""
Product Factory - Extensible Factory using Strategy Pattern
Delegates to specialized product factories for enhanced extensibility
"""
import logging
from typing import Dict, Any, List, Optional
from .extensible_product_factory import ExtensibleProductFactory
from services.seo.seo_orchestrator import SEOOrchestrator

logger = logging.getLogger(__name__)

class ProductFactory:
    """
    Main product factory that delegates to extensible specialized factories
    Maintains backward compatibility while using new extensible architecture
    """
    
    def __init__(self):
        """Initialize product factory with extensible architecture"""
        self.extensible_factory = ExtensibleProductFactory()
        logger.info("ProductFactory initialized with extensible architecture")
    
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
        Create WooCommerce product data structure using extensible factories
        
        Args:
            product_type: Type of product (playmat, atc, or custom)
            prompt: Original image prompt
            user_name: Discord user name
            user_id: Discord user ID
            description: Product description
            tags: Product tags
            images_data: Optional image data
            enhanced_metadata: Optional enhanced metadata
            
        Returns:
            WooCommerce product data dictionary
        """
        return self.extensible_factory.create_product_data(
            product_type=product_type,
            prompt=prompt,
            user_name=user_name,
            user_id=user_id,
            description=description,
            tags=tags,
            images_data=images_data,
            enhanced_metadata=enhanced_metadata,
            discord_username=discord_username
        )
    
    def get_product_filename(self, product_type: str, sku: str) -> str:
        """Get filename for product image using extensible factory"""
        return self.extensible_factory.get_product_filename(product_type, sku)
    
    def determine_product_type(self, aspect_ratio: str) -> str:
        """Determine product type based on aspect ratio using extensible factory"""
        return self.extensible_factory.determine_product_type(aspect_ratio)
    
    def get_available_product_types(self) -> List[str]:
        """Get list of available product types"""
        return self.extensible_factory.get_available_product_types()
    
    def get_product_types_info(self) -> Dict[str, Dict[str, Any]]:
        """Get detailed information about all product types"""
        return self.extensible_factory.get_product_types_info()
    
    def add_custom_product_type(self, product_type: str, factory_class, aspect_ratios: Optional[List[str]] = None):
        """Add a new custom product type for extensibility"""
        return self.extensible_factory.add_custom_product_type(product_type, factory_class, aspect_ratios)
    
    def register_aspect_ratio_mapping(self, aspect_ratio: str, product_type: str):
        """Register aspect ratio to product type mapping"""
        return self.extensible_factory.register_aspect_ratio_mapping(aspect_ratio, product_type)
    
    def validate_product_data(self, product_type: str, product_data: Dict[str, Any]) -> bool:
        """Validate product data using appropriate factory"""
        return self.extensible_factory.validate_product_data(product_type, product_data)
    
    def get_factory_statistics(self) -> Dict[str, Any]:
        """Get statistics about registered factories"""
        return self.extensible_factory.get_factory_statistics()
    
    # Backward compatibility properties
    @property
    def PRODUCT_TYPES(self) -> Dict[str, Dict[str, Any]]:
        """Backward compatibility: return product types info"""
        return self.extensible_factory.get_product_types_info()