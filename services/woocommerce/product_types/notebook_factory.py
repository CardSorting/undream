"""
Notebook Product Factory - SOLID compliant implementation
Handles all notebook product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class NotebookFactory(BaseProductFactory):
    """Factory for creating notebook products"""
    
    def __init__(self):
        """Initialize notebook factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Notebook",
            price="16.99",
            category="Custom Stationery",
            filename_prefix="custom_notebook",
            sku_prefix="NOTEBOOK",
            description_template="Premium quality custom notebook with unique artwork design, 120 lined pages with spiral binding for professional use",
            short_description_template="Custom printed notebook with unique artwork, 120 lined pages with spiral binding",
            max_name_length=50,
            stock_quantity=40,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Notebook factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return notebook product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "notebook"
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Customize notebook specific product data"""
        
        product_data["attributes"] = self._create_notebook_attributes(enhanced_metadata)
        product_data["tags"].extend(self._get_notebook_tags(enhanced_metadata))
        
        product_data["meta_data"].extend([
            {"key": "_page_count", "value": "120"},
            {"key": "_paper_type", "value": "Lined"},
            {"key": "_binding", "value": "Spiral Bound"}
        ])
        
        return product_data
    
    def _create_notebook_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for notebooks"""
        attributes = [
            {
                "name": "Size",
                "options": ["A5 (5.8 x 8.3 inches)"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Pages",
                "options": ["120 pages"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Paper Type",
                "options": ["Lined", "Dotted", "Plain"],
                "variation": True,
                "visible": True
            },
            {
                "name": "Binding",
                "options": ["Spiral Bound"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Cover",
                "options": ["Hard Cover"],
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
    
    def _get_notebook_tags(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Get notebook specific tags"""
        tags = [
            {"name": "custom-notebook"},
            {"name": "spiral-bound"},
            {"name": "hard-cover"},
            {"name": "lined-pages"},
            {"name": "stationery"},
            {"name": "custom-design"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                tags.append({"name": f"style-{style_tag}"})
        
        return tags