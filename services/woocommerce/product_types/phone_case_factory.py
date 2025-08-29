"""
Phone Case Product Factory - SOLID compliant implementation
Handles all phone case product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class PhoneCaseFactory(BaseProductFactory):
    """Factory for creating phone case products"""
    
    def __init__(self):
        """Initialize phone case factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Phone Case",
            price="19.99",
            category="Custom Phone Accessories",
            filename_prefix="custom_phone_case",
            sku_prefix="PHONE",
            description_template="Premium quality custom phone case with unique artwork design, durable protection with anti-scratch coating",
            short_description_template="Custom printed phone case with unique artwork, durable protection and anti-scratch coating",
            max_name_length=50,
            stock_quantity=25,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Phone case factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return phone case product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "phone_case"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize phone case specific product data"""
        
        # Add phone case specific attributes
        product_data["attributes"] = self._create_phone_case_attributes(enhanced_metadata)
        
        # Enhance tags with phone case specific tags
        product_data["tags"].extend(self._get_phone_case_tags(enhanced_metadata))
        
        # Add phone case specific meta data
        product_data["meta_data"].extend([
            {"key": "_case_material", "value": "TPU"},
            {"key": "_protection_level", "value": "Standard"},
            {"key": "_wireless_charging", "value": "Compatible"}
        ])
        
        return product_data
    
    def _create_phone_case_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for phone cases"""
        attributes = [
            {
                "name": "Material",
                "options": ["TPU", "Hard Plastic"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Protection",
                "options": ["Standard Protection"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Compatibility",
                "options": ["iPhone 14", "iPhone 15", "Samsung Galaxy S24", "Google Pixel 8"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Features",
                "options": ["Wireless Charging Compatible", "Precise Cutouts"],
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
    
    def _get_phone_case_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get phone case specific tags"""
        tags = [
            {"name": "custom-phone-case"},
            {"name": "tpu-material"},
            {"name": "wireless-charging"},
            {"name": "precise-cutouts"},
            {"name": "custom-design"},
            {"name": "phone-protection"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags