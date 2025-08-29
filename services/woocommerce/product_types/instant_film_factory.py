"""
Instant Film Product Factory
Creates instant film products with vintage Polaroid-style printing and nostalgic appeal
"""

from typing import Dict, Any, List, Optional
import logging

from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)


class InstantFilmFactory(BaseProductFactory):
    """Factory for creating instant film print products"""
    
    def __init__(self):
        """Initialize instant film factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Custom Instant Film Print",
            price="12.99",
            category="Instant Film & Vintage Prints",
            filename_prefix="custom_instant_film",
            sku_prefix="FILM",
            description_template="Nostalgic instant film print with your custom artwork, featuring authentic vintage styling and premium photo paper quality",
            short_description_template="Vintage-style instant film print with custom artwork on premium photo paper",
            max_name_length=45,
            stock_quantity=35,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Instant film factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return instant film product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "instant_film"
    
    def create_product_data(self, 
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create instant film-specific product data"""
        
        product_data = super().create_product_data(
            prompt, user_name, user_id, description, tags, images_data, enhanced_metadata
        )
        
        return self.customize_product_data(product_data, prompt, enhanced_metadata)
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize instant film specific product data"""
        
        product_data["attributes"] = self._create_instant_film_attributes(enhanced_metadata)
        
        # Add instant film-specific metadata
        product_data["meta_data"].extend([
            {"key": "_print_format", "value": "instant_film"},
            {"key": "_paper_type", "value": "premium_photo"},
            {"key": "_vintage_style", "value": "polaroid"},
            {"key": "_border_style", "value": "classic_white"},
            {"key": "_finish_type", "value": "glossy"}
        ])
        
        return product_data
    
    def _create_instant_film_attributes(self, enhanced_metadata: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create instant film-specific attributes"""
        attributes = [
            {
                "name": "Size",
                "options": ["3.1\" x 3.1\" (Classic)", "3.4\" x 4.2\" (Wide)"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Paper Type",
                "options": ["Premium Photo Paper"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Style",
                "options": ["Classic Polaroid", "Modern Instant"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Border",
                "options": ["White Border", "Borderless"],
                "variation": True,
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
                "options": ["Vintage Aesthetic", "Archival Quality", "Fade Resistant"],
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
        """Generate filename for instant film product image"""
        return f"custom_instant_film_{sku.lower()}.png"
    
    def validate_product_data(self, product_data: Dict[str, Any]) -> bool:
        """Validate instant film product data"""
        required_fields = ["name", "regular_price", "description", "sku"]
        
        for field in required_fields:
            if field not in product_data or not product_data[field]:
                logger.error(f"Missing required field for instant film: {field}")
                return False
        
        # Validate price is reasonable for instant film prints
        try:
            price = float(product_data["regular_price"])
            if price < 5.0 or price > 50.0:
                logger.warning(f"Instant film price may be outside normal range: ${price}")
        except (ValueError, TypeError):
            logger.error("Invalid price format for instant film")
            return False
        
        logger.info("Instant film product data validation successful")
        return True