"""
Sweatshirt Product Factory - SOLID compliant implementation
Handles all sweatshirt product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class SweatshirtFactory(BaseProductFactory):
    """Factory for creating sweatshirt products"""
    
    def __init__(self):
        """Initialize sweatshirt factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Sweatshirt",
            price="34.99",
            category="Custom Sweatshirts",
            filename_prefix="custom_sweatshirt",
            sku_prefix="SWEAT",
            description_template="Premium quality custom sweatshirt with unique artwork design printed on comfortable cotton-polyester blend fabric",
            short_description_template="Custom printed sweatshirt with unique artwork on premium cotton-polyester blend fabric",
            max_name_length=55,
            stock_quantity=25,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Sweatshirt factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return sweatshirt product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "sweatshirt"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize sweatshirt specific product data"""
        
        product_data["attributes"] = self._create_sweatshirt_attributes(enhanced_metadata)
        product_data["tags"].extend(self._get_sweatshirt_tags(enhanced_metadata))
        
        product_data["meta_data"].extend([
            {"key": "_material_blend", "value": "50% Cotton, 50% Polyester"},
            {"key": "_weight", "value": "Mid-weight fleece"},
            {"key": "_neckline", "value": "Crew neck"}
        ])
        
        return product_data
    
    def _create_sweatshirt_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for sweatshirts"""
        attributes = [
            {
                "name": "Material",
                "options": ["50% Cotton, 50% Polyester"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Weight",
                "options": ["Mid-weight fleece"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Fit",
                "options": ["Relaxed Fit", "Unisex"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Neckline",
                "options": ["Crew Neck"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Size Range",
                "options": ["XS", "S", "M", "L", "XL", "2XL", "3XL"],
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
    
    def _get_sweatshirt_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get sweatshirt specific tags"""
        tags = [
            {"name": "custom-sweatshirt"},
            {"name": "premium-fleece"},
            {"name": "crew-neck"},
            {"name": "custom-design"},
            {"name": "unisex-fit"},
            {"name": "cotton-blend"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags