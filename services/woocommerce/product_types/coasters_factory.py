"""
Coasters Product Factory - SOLID compliant implementation
Handles all coasters product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class CoastersFactory(BaseProductFactory):
    """Factory for creating coasters products"""
    
    def __init__(self):
        """Initialize coasters factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Coasters Set",
            price="16.99",
            category="Custom Coasters",
            filename_prefix="custom_coasters",
            sku_prefix="COA",
            description_template="Set of 4 premium ceramic coasters with custom artwork design, cork backing for table protection, perfect for home and office use",
            short_description_template="Set of 4 custom printed ceramic coasters with unique artwork and cork backing",
            max_name_length=50,
            stock_quantity=40,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Coasters factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return coasters product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "coasters"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize coasters specific product data"""
        
        product_data["attributes"] = self._create_coasters_attributes(enhanced_metadata)
        product_data["tags"].extend(self._get_coasters_tags(enhanced_metadata))
        
        product_data["meta_data"].extend([
            {"key": "_size", "value": "4x4 inches"},
            {"key": "_material", "value": "Ceramic with cork backing"},
            {"key": "_quantity", "value": "Set of 4"},
            {"key": "_thickness", "value": "0.25 inches"},
            {"key": "_water_resistant", "value": "Yes"},
            {"key": "_non_slip", "value": "Yes"}
        ])
        
        return product_data
    
    def _create_coasters_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for coasters"""
        attributes = [
            {
                "name": "Set Size",
                "options": ["Set of 4", "Set of 6", "Set of 8"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Material",
                "options": ["Ceramic with cork", "Stone with cork", "Hardboard with cork"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Shape",
                "options": ["Square", "Round", "Hexagon"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Size",
                "options": ["3.5x3.5 inches", "4x4 inches", "4.5x4.5 inches"],
                "variation": True,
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
    
    def _get_coasters_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get coasters specific tags"""
        tags = [
            {"name": "custom-coasters"},
            {"name": "ceramic-coasters"},
            {"name": "cork-backing"},
            {"name": "home-decor"},
            {"name": "table-protection"},
            {"name": "custom-design"},
            {"name": "water-resistant"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags