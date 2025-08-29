"""
Tote Bag Product Factory - SOLID compliant implementation
Handles all tote bag product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class ToteBagFactory(BaseProductFactory):
    """Factory for creating tote bag products"""
    
    def __init__(self):
        """Initialize tote bag factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Tote Bag",
            price="22.99",
            category="Custom Bags",
            filename_prefix="custom_tote_bag",
            sku_prefix="TOT",
            description_template="Durable canvas tote bag with custom artwork design, perfect for shopping, daily use, and eco-friendly lifestyle",
            short_description_template="Custom printed canvas tote bag with unique artwork, eco-friendly and durable",
            max_name_length=50,
            stock_quantity=30,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Tote bag factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return tote bag product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "tote_bag"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize tote bag specific product data"""
        
        product_data["attributes"] = self._create_tote_bag_attributes(enhanced_metadata)
        product_data["tags"].extend(self._get_tote_bag_tags(enhanced_metadata))
        
        product_data["meta_data"].extend([
            {"key": "_size", "value": "15x16 inches"},
            {"key": "_material", "value": "100% cotton canvas"},
            {"key": "_handle_length", "value": "22 inches"},
            {"key": "_capacity", "value": "Large"},
            {"key": "_eco_friendly", "value": "Yes"},
            {"key": "_machine_washable", "value": "Yes"}
        ])
        
        return product_data
    
    def _create_tote_bag_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for tote bags"""
        attributes = [
            {
                "name": "Size",
                "options": ["Small (12x14)", "Medium (15x16)", "Large (18x20)"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Material",
                "options": ["100% cotton canvas", "Organic cotton", "Heavy canvas"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Handle Type",
                "options": ["Long handles", "Short handles", "Both"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Color",
                "options": ["Natural", "Black", "Navy", "White"],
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
    
    def _get_tote_bag_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get tote bag specific tags"""
        tags = [
            {"name": "custom-tote-bag"},
            {"name": "canvas-bag"},
            {"name": "eco-friendly"},
            {"name": "reusable-bag"},
            {"name": "shopping-bag"},
            {"name": "custom-design"},
            {"name": "machine-washable"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags