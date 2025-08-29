"""
Poster Product Factory - SOLID compliant implementation
Handles all poster product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class PosterFactory(BaseProductFactory):
    """Factory for creating poster products"""
    
    def __init__(self):
        """Initialize poster factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Poster",
            price="24.99",
            category="Custom Posters",
            filename_prefix="custom_poster",
            sku_prefix="PST",
            description_template="High-quality custom printed poster with vibrant colors on premium paper stock, perfect for home and office decoration",
            short_description_template="Custom printed poster with unique artwork on premium paper",
            max_name_length=50,
            stock_quantity=25,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Poster factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return poster product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "poster"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize poster specific product data"""
        
        product_data["attributes"] = self._create_poster_attributes(enhanced_metadata)
        product_data["tags"].extend(self._get_poster_tags(enhanced_metadata))
        
        product_data["meta_data"].extend([
            {"key": "_size", "value": "8x10 inches"},
            {"key": "_paper_type", "value": "Premium matte"},
            {"key": "_paper_weight", "value": "200gsm"},
            {"key": "_finish", "value": "Matte"},
            {"key": "_fade_resistant", "value": "Yes"}
        ])
        
        return product_data
    
    def _create_poster_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for posters"""
        attributes = [
            {
                "name": "Size",
                "options": ["8x10 inches"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Paper Type",
                "options": ["Premium matte", "Glossy photo", "Fine art"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Paper Weight",
                "options": ["170gsm", "200gsm", "300gsm"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Finish",
                "options": ["Matte", "Glossy", "Satin"],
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
    
    def _get_poster_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get poster specific tags"""
        tags = [
            {"name": "custom-poster"},
            {"name": "wall-art"},
            {"name": "home-decor"},
            {"name": "office-decor"},
            {"name": "premium-paper"},
            {"name": "fade-resistant"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags