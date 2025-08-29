"""
Pinback Button Product Factory - SOLID compliant implementation
Handles all pinback button product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class PinbackButtonFactory(BaseProductFactory):
    """Factory for creating pinback button products"""
    
    def __init__(self):
        """Initialize pinback button factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Pinback Button",
            price="8.99",
            category="Custom Accessories",
            filename_prefix="custom_pin",
            sku_prefix="PIN",
            description_template="Premium quality custom pinback button with unique artwork design, 3x3 inch size with mylar protective coating",
            short_description_template="Custom printed pinback button with unique artwork, 3x3 inch with protective coating",
            max_name_length=50,
            stock_quantity=100,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Pinback button factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return pinback button product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "pinback_button"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize pinback button specific product data"""
        
        product_data["attributes"] = self._create_pin_attributes(enhanced_metadata)
        product_data["tags"].extend(self._get_pin_tags(enhanced_metadata))
        
        product_data["meta_data"].extend([
            {"key": "_diameter", "value": "3x3 inches"},
            {"key": "_backing", "value": "Metal pin back"},
            {"key": "_finish", "value": "Mylar protective coating"}
        ])
        
        return product_data
    
    def _create_pin_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for pinback buttons"""
        attributes = [
            {
                "name": "Size",
                "options": ["3x3 inches"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Backing",
                "options": ["Metal Pin Back"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Finish",
                "options": ["Mylar Protective Coating"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Shape",
                "options": ["Round"],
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
    
    def _get_pin_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get pinback button specific tags"""
        tags = [
            {"name": "custom-pin"},
            {"name": "pinback-button"},
            {"name": "metal-backing"},
            {"name": "mylar-coating"},
            {"name": "collectible"},
            {"name": "custom-design"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags