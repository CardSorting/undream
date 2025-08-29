"""
Sticker Product Factory
Creates sticker products with vinyl material specifications and weatherproof features
"""

from typing import Dict, Any, List, Optional
import logging

from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)


class StickerFactory(BaseProductFactory):
    """Factory for creating vinyl sticker products"""
    
    def __init__(self):
        """Initialize sticker factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Vinyl Sticker",
            price="4.99",
            category="Custom Stickers & Decals",
            filename_prefix="custom_sticker",
            sku_prefix="STICK",
            description_template="Weather-resistant vinyl sticker with vibrant colors and strong adhesive backing, perfect for indoor and outdoor use",
            short_description_template="Durable vinyl sticker with vibrant artwork, weatherproof and UV-resistant",
            max_name_length=40,
            stock_quantity=50,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Sticker factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return sticker product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "sticker"
    
    def create_product_data(self, 
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create sticker-specific product data"""
        
        product_data = super().create_product_data(
            prompt, user_name, user_id, description, tags, images_data, enhanced_metadata
        )
        
        return self.customize_product_data(product_data, prompt, enhanced_metadata)
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize sticker specific product data"""
        
        product_data["attributes"] = self._create_sticker_attributes(enhanced_metadata)
        
        # Add sticker-specific metadata
        product_data["meta_data"].extend([
            {"key": "_waterproof", "value": "true"},
            {"key": "_uv_resistant", "value": "true"},
            {"key": "_removable", "value": "true"},
            {"key": "_material_type", "value": "vinyl"},
            {"key": "_finish_options", "value": "glossy,matte"}
        ])
        
        return product_data
    
    def _create_sticker_attributes(self, enhanced_metadata: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create sticker-specific attributes"""
        attributes = [
            {
                "name": "Size",
                "options": ["2\" x 2\"", "3\" x 3\"", "4\" x 4\"", "3\" x 5\""],
                "variation": True,
                "visible": True
            },
            {
                "name": "Material",
                "options": ["Premium Vinyl"],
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
                "name": "Features",
                "options": ["Waterproof", "UV Resistant", "Removable"],
                "variation": False,
                "visible": True
            }
        ]
        
        # Add style attribute if available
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
    
    def get_product_filename(self, sku: str) -> str:
        """Generate filename for sticker product image"""
        return f"custom_sticker_{sku.lower()}.png"
    
    def validate_product_data(self, product_data: Dict[str, Any]) -> bool:
        """Validate sticker product data"""
        required_fields = ["name", "regular_price", "description", "sku"]
        
        for field in required_fields:
            if field not in product_data or not product_data[field]:
                logger.error(f"Missing required field for sticker: {field}")
                return False
        
        # Validate price is reasonable for stickers
        try:
            price = float(product_data["regular_price"])
            if price < 1.0 or price > 25.0:
                logger.warning(f"Sticker price may be outside normal range: ${price}")
        except (ValueError, TypeError):
            logger.error("Invalid price format for sticker")
            return False
        
        logger.info("Sticker product data validation successful")
        return True