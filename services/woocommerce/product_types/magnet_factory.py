"""
Magnet Product Factory - SOLID compliant implementation
Handles all magnet product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class MagnetFactory(BaseProductFactory):
    """Factory for creating magnet products"""
    
    def __init__(self):
        """Initialize magnet factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Magnet",
            price="6.99",
            category="Custom Magnets",
            filename_prefix="custom_magnet",
            sku_prefix="MAG",
            description_template="High-quality custom printed magnet with unique artwork design, perfect for refrigerators, filing cabinets, and magnetic surfaces",
            short_description_template="Custom printed magnet with unique artwork, strong magnetic hold",
            max_name_length=50,
            stock_quantity=50,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Magnet factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return magnet product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "magnet"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize magnet specific product data"""
        
        product_data["attributes"] = self._create_magnet_attributes(enhanced_metadata)
        product_data["tags"].extend(self._get_magnet_tags(enhanced_metadata))
        
        product_data["meta_data"].extend([
            {"key": "_size", "value": "3x3 inches"},
            {"key": "_material", "value": "Magnetic vinyl"},
            {"key": "_thickness", "value": "0.030 inches"},
            {"key": "_finish", "value": "Glossy"},
            {"key": "_magnetic_strength", "value": "Strong hold"}
        ])
        
        return product_data
    
    def _create_magnet_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for magnets"""
        attributes = [
            {
                "name": "Size",
                "options": ["2x2 inches", "3x3 inches", "4x4 inches"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Material",
                "options": ["Magnetic vinyl"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Finish",
                "options": ["Glossy", "Matte"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Shape",
                "options": ["Square", "Round", "Custom"],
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
    
    def _get_magnet_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get magnet specific tags"""
        tags = [
            {"name": "custom-magnet"},
            {"name": "refrigerator-magnet"},
            {"name": "magnetic-vinyl"},
            {"name": "custom-design"},
            {"name": "home-decor"},
            {"name": "office-supplies"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags