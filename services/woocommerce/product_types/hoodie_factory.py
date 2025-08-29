"""
Hoodie Product Factory - SOLID compliant implementation
Handles all hoodie product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class HoodieFactory(BaseProductFactory):
    """Factory for creating hoodie products"""
    
    def __init__(self):
        """Initialize hoodie factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art Hoodie",
            price="39.99",
            category="Custom Hoodies",
            filename_prefix="custom_hoodie",
            sku_prefix="HOODIE",
            description_template="Premium quality custom hoodie with unique artwork design printed on comfortable cotton blend fabric with drawstring hood",
            short_description_template="Custom printed hoodie with unique artwork on premium cotton blend fabric with drawstring hood",
            max_name_length=55,
            stock_quantity=30,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Hoodie factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return hoodie product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "hoodie"
    
    def create_product_data(self, 
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create WooCommerce product data for hoodie"""
        
        sku = self._generate_sku(user_name)
        product_name = self._generate_product_name(prompt)
        
        product_data = {
            "name": f"{product_name} - {self.product_configuration.name}",
            "type": "simple",
            "regular_price": str(self.product_configuration.price),
            "description": self._create_hoodie_description(description, prompt, user_name, enhanced_metadata),
            "short_description": f"Premium quality custom hoodie featuring your unique design",
            "categories": [{"name": self.product_configuration.category}],
            "tags": self._enhance_hoodie_tags(tags, enhanced_metadata),
            "sku": sku,
            "manage_stock": True,
            "stock_quantity": self.product_configuration.stock_quantity,
            "shipping_class": self.product_configuration.shipping_class,
            "status": "publish",
            "catalog_visibility": "visible",
            "featured": False,
            "attributes": self._create_hoodie_attributes(enhanced_metadata),
            "meta_data": [
                {"key": "_product_type", "value": "hoodie"},
                {"key": "_custom_design", "value": "true"},
                {"key": "_created_by_user", "value": user_name},
                {"key": "_original_prompt", "value": prompt}
            ]
        }
        
        if images_data:
            product_data["images"] = images_data
        
        logger.info(f"Created hoodie product data for SKU: {sku}")
        return product_data
    
    def _create_hoodie_description(self, base_description: str, prompt: str, 
                                  user_name: str, enhanced_metadata: Optional[Dict[str, Any]] = None) -> str:
        """Create enhanced HTML description for hoodie products"""
        
        style_info = ""
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            style_info = f"""
            <div class="style-details">
                <h4>🎨 Design Style</h4>
                <p><strong>Primary Style:</strong> {style_data.get('primary_style', 'Contemporary')}</p>
                <p><strong>Color Palette:</strong> {style_data.get('dominant_colors', 'Multi-color')}</p>
                <p><strong>Mood:</strong> {style_data.get('mood', 'Creative')}</p>
            </div>
            """
        
        quality_info = """
        <div class="product-features">
            <h4>👔 Product Features</h4>
            <ul>
                <li><strong>Premium Quality:</strong> 50% Cotton, 50% Polyester fleece</li>
                <li><strong>Comfort:</strong> Ultra-soft brushed fleece interior</li>
                <li><strong>Warmth:</strong> Mid-weight fleece for all-season comfort</li>
                <li><strong>Details:</strong> Double-lined hood with drawstring</li>
                <li><strong>Durability:</strong> Double-needle stitching throughout</li>
                <li><strong>Print:</strong> High-quality direct-to-garment printing</li>
                <li><strong>Care:</strong> Machine washable, tumble dry low</li>
            </ul>
        </div>
        """
        
        sizing_info = """
        <div class="sizing-guide">
            <h4>📏 Sizing Guide</h4>
            <p>Our hoodies feature a relaxed fit with room for layering. Check our size chart for measurements.</p>
            <p><strong>Fit:</strong> Unisex sizing, relaxed fit</p>
        </div>
        """
        
        return f"""
        <div class="custom-hoodie-description">
            {base_description}
            
            {style_info}
            
            {quality_info}
            
            {sizing_info}
            
            <div class="custom-design-info">
                <h4>✨ About This Design</h4>
                <p>This unique hoodie features an original design created specifically for this product. 
                Each hoodie is printed on-demand using premium direct-to-garment printing technology.</p>
                <p><em>Original concept by {user_name}</em></p>
            </div>
        </div>
        """
    
    def _enhance_hoodie_tags(self, base_tags: List[Dict[str, str]], 
                            enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Add hoodie-specific tags"""
        enhanced_tags = base_tags.copy()
        
        hoodie_tags = [
            {"name": "custom-hoodie"},
            {"name": "premium-fleece"},
            {"name": "double-lined-hood"},
            {"name": "custom-design"},
            {"name": "unisex-fit"},
            {"name": "all-season"}
        ]
        
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                hoodie_tags.append({"name": f"style-{style_tag}"})
        
        enhanced_tags.extend(hoodie_tags)
        return enhanced_tags
    
    def _create_hoodie_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for hoodies"""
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
    
    def get_product_filename(self, sku: str) -> str:
        """Generate filename for hoodie product image"""
        return f"custom_hoodie_{sku.lower()}.png"
    
    def validate_product_data(self, product_data: Dict[str, Any]) -> bool:
        """Validate hoodie product data"""
        required_fields = ["name", "regular_price", "description", "sku"]
        
        for field in required_fields:
            if field not in product_data or not product_data[field]:
                logger.error(f"Missing required field for hoodie: {field}")
                return False
        
        try:
            price = float(product_data["regular_price"])
            if price < 25.0 or price > 150.0:
                logger.warning(f"Hoodie price may be outside normal range: ${price}")
        except (ValueError, TypeError):
            logger.error("Invalid price format for hoodie")
            return False
        
        return True
    
    def _generate_product_name(self, prompt: str) -> str:
        """Generate concise product name from prompt"""
        cleaned_prompt = prompt.strip()
        if len(cleaned_prompt) > 30:
            cleaned_prompt = cleaned_prompt[:27] + "..."
        return f"Custom Art Design"
    
    def _generate_sku(self, user_name: str) -> str:
        """Generate unique SKU for hoodie"""
        import time
        timestamp = int(time.time()) % 10000
        clean_username = ''.join(c for c in user_name if c.isalnum())[:8]
        return f"{self.product_configuration.sku_prefix}{clean_username.upper()}{timestamp:04d}"