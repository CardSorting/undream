"""
Business Card Product Factory
Creates professional business card products with premium paper stock and printing options
"""

from typing import Dict, Any, List, Optional
import logging

from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)


class BusinessCardFactory(BaseProductFactory):
    """Factory for creating premium business card products"""
    
    def __init__(self):
        """Initialize business card factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Business Cards",
            price="29.99",
            category="Business Cards & Stationery",
            filename_prefix="custom_business_card",
            sku_prefix="BIZCD",
            description_template="Professional business cards printed on premium cardstock with your custom artwork design, perfect for networking and brand representation",
            short_description_template="Premium business cards with custom artwork on high-quality cardstock, professional finish",
            max_name_length=50,
            stock_quantity=25,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Business card factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return business card product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "business_card"
    
    def create_product_data(self, 
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create business card-specific product data"""
        
        product_data = super().create_product_data(
            prompt, user_name, user_id, description, tags, images_data, enhanced_metadata
        )
        
        return self.customize_product_data(product_data, prompt, enhanced_metadata)
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize business card specific product data"""
        
        product_data["attributes"] = self._create_business_card_attributes(enhanced_metadata)
        
        # Add business card-specific metadata
        product_data["meta_data"].extend([
            {"key": "_paper_weight", "value": "350gsm"},
            {"key": "_finish_type", "value": "matte,gloss,uncoated"},
            {"key": "_standard_size", "value": "3.5x2 inches"},
            {"key": "_quantity_options", "value": "50,100,250"},
            {"key": "_print_sides", "value": "single"}
        ])
        
        return product_data
    
    def _create_business_card_attributes(self, enhanced_metadata: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create business card-specific attributes"""
        attributes = [
            {
                "name": "Quantity",
                "options": ["50 Cards", "100 Cards", "250 Cards"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Paper Stock",
                "options": ["350gsm Premium Cardstock"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Finish",
                "options": ["Matte", "Gloss", "Uncoated"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Print Sides",
                "options": ["Single-sided"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Size",
                "options": ["Standard (3.5\" x 2\")"],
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
        """Generate filename for business card product image"""
        return f"custom_business_card_{sku.lower()}.png"
    
    def validate_product_data(self, product_data: Dict[str, Any]) -> bool:
        """Validate business card product data"""
        required_fields = ["name", "regular_price", "description", "sku"]
        
        for field in required_fields:
            if field not in product_data or not product_data[field]:
                logger.error(f"Missing required field for business card: {field}")
                return False
        
        # Validate price is reasonable for business cards
        try:
            price = float(product_data["regular_price"])
            if price < 15.0 or price > 100.0:
                logger.warning(f"Business card price may be outside normal range: ${price}")
        except (ValueError, TypeError):
            logger.error("Invalid price format for business card")
            return False
        
        logger.info("Business card product data validation successful")
        return True