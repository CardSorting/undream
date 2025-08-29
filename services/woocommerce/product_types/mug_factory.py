"""
Mug Product Factory - SOLID compliant implementation
Handles all mug product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class MugFactory(BaseProductFactory):
    """Factory for creating mug products"""
    
    def __init__(self):
        """Initialize mug factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Coffee Mug",
            price="18.99",
            category="Custom Drinkware",
            filename_prefix="custom_mug",
            sku_prefix="MUG",
            description_template="Premium quality ceramic coffee mug with unique artwork design, dishwasher safe and microwave safe for daily use",
            short_description_template="Custom printed ceramic coffee mug with unique artwork, dishwasher and microwave safe",
            max_name_length=50,
            stock_quantity=35,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Mug factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return mug product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "mug"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize mug specific product data"""
        
        product_data["attributes"] = self._create_mug_attributes(enhanced_metadata)
        product_data["tags"].extend(self._get_mug_tags(enhanced_metadata))
        
        product_data["meta_data"].extend([
            {"key": "_capacity", "value": "11oz"},
            {"key": "_material", "value": "Ceramic"},
            {"key": "_dishwasher_safe", "value": "Yes"},
            {"key": "_microwave_safe", "value": "Yes"}
        ])
        
        return product_data
    
    def _create_mug_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for mugs"""
        attributes = [
            {
                "name": "Capacity",
                "options": ["11oz", "15oz"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Material",
                "options": ["Ceramic"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Features",
                "options": ["Dishwasher Safe", "Microwave Safe", "Durable Print"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Handle",
                "options": ["C-Handle"],
                "variation": False,
                "visible": True
            }
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                attributes.append({
                    "name": "Design Style",
                    "options": [style_data["primary_style"]],
                    "variation": False,
                    "visible": True
                })
        
        return attributes
    
    def _get_mug_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get mug specific tags"""
        tags = [
            {"name": "custom-mug"},
            {"name": "ceramic-mug"},
            {"name": "dishwasher-safe"},
            {"name": "microwave-safe"},
            {"name": "coffee-mug"},
            {"name": "custom-design"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags