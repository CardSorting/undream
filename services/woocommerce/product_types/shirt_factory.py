"""
Shirt Product Factory - SOLID compliant implementation
Handles all T-shirt product creation with specialized pricing and descriptions
"""
import logging
from typing import Dict, Any, List, Optional
from .base_product import BaseProductFactory, ProductConfiguration

logger = logging.getLogger(__name__)

class ShirtFactory(BaseProductFactory):
    """Factory for creating T-shirt products"""
    
    def __init__(self):
        """Initialize shirt factory with specialized configuration"""
        self._config = ProductConfiguration(
            name="Premium Custom Art T-Shirt",
            price="24.99",
            category="Custom T-Shirts",
            filename_prefix="custom_shirt",
            sku_prefix="SHIRT",
            description_template="Premium quality custom t-shirt with unique artwork design printed on comfortable cotton blend fabric",
            short_description_template="Custom printed t-shirt with unique artwork on premium cotton blend fabric",
            max_name_length=55,
            stock_quantity=50,
            shipping_class="standard"
        )
        super().__init__()
        logger.info("Shirt factory initialized")
    
    @property
    def product_configuration(self) -> ProductConfiguration:
        """Return shirt product configuration"""
        return self._config
    
    def get_product_type_key(self) -> str:
        """Return product type key"""
        return "shirt"
    
    def create_product_data(self, 
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create WooCommerce product data for T-shirt"""
        
        sku = self._generate_sku(user_name)
        product_name = self._generate_product_name(prompt)
        
        product_data = {
            "name": f"{product_name} - {self.product_configuration.name}",
            "type": "simple",
            "regular_price": str(self.product_configuration.price),
            "description": self._create_shirt_description(description, prompt, user_name, enhanced_metadata),
            "short_description": f"Premium quality custom T-shirt featuring your unique design",
            "categories": [{"name": self.product_configuration.category}],
            "tags": self._enhance_shirt_tags(tags, enhanced_metadata),
            "sku": sku,
            "manage_stock": True,
            "stock_quantity": self.product_configuration.stock_quantity,
            "shipping_class": self.product_configuration.shipping_class,
            "status": "publish",
            "catalog_visibility": "visible",
            "featured": False,
            "attributes": self._create_shirt_attributes(enhanced_metadata),
            "meta_data": [
                {"key": "_product_type", "value": "shirt"},
                {"key": "_custom_design", "value": "true"},
                {"key": "_created_by_user", "value": user_name},
                {"key": "_original_prompt", "value": prompt}
            ]
        }
        
        # Add images if provided
        if images_data:
            product_data["images"] = images_data
        
        logger.info(f"Created shirt product data for SKU: {sku}")
        return product_data
    
    def _create_shirt_description(self, base_description: str, prompt: str, 
                                 user_name: str, enhanced_metadata: Optional[Dict[str, Any]] = None) -> str:
        """Create enhanced HTML description for T-shirt products"""
        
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
            <h4>👕 Product Features</h4>
            <ul>
                <li><strong>Premium Quality:</strong> 100% Cotton or Cotton Blend</li>
                <li><strong>Comfort Fit:</strong> Pre-shrunk and soft-washed</li>
                <li><strong>Durable Print:</strong> High-quality direct-to-garment printing</li>
                <li><strong>Size Range:</strong> Available in XS-3XL sizes</li>
                <li><strong>Care Instructions:</strong> Machine washable, tumble dry low</li>
            </ul>
        </div>
        """
        
        sizing_info = """
        <div class="sizing-guide">
            <h4>📏 Sizing Guide</h4>
            <p>Please refer to our size chart for the perfect fit. Our shirts run true to size with a comfortable regular fit.</p>
        </div>
        """
        
        return f"""
        <div class="custom-shirt-description">
            {base_description}
            
            {style_info}
            
            {quality_info}
            
            {sizing_info}
            
            <div class="custom-design-info">
                <h4>✨ About This Design</h4>
                <p>This unique T-shirt features an original design created specifically for this product. 
                Each shirt is printed on-demand to ensure the highest quality and freshness.</p>
                <p><em>Original concept by {user_name}</em></p>
            </div>
        </div>
        """
    
    def _enhance_shirt_tags(self, base_tags: List[Dict[str, str]], 
                           enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
        """Add shirt-specific tags"""
        enhanced_tags = base_tags.copy()
        
        # Add shirt-specific tags
        shirt_tags = [
            {"name": "custom-tshirt"},
            {"name": "premium-cotton"},
            {"name": "direct-to-garment"},
            {"name": "custom-design"},
            {"name": "comfortable-fit"},
            {"name": "machine-washable"}
        ]
        
        # Add style-based tags if available
        if enhanced_metadata and "style_analysis" in enhanced_metadata:
            style_data = enhanced_metadata["style_analysis"]
            if "primary_style" in style_data:
                style_tag = style_data["primary_style"].lower().replace(" ", "-")
                shirt_tags.append({"name": f"style-{style_tag}"})
        
        enhanced_tags.extend(shirt_tags)
        return enhanced_tags
    
    def _create_shirt_attributes(self, enhanced_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Create product attributes for T-shirts"""
        attributes = [
            {
                "name": "Material",
                "options": ["100% Cotton", "Cotton Blend"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Print Method",
                "options": ["Direct-to-Garment"],
                "variation": False,
                "visible": True
            },
            {
                "name": "Fit",
                "options": ["Regular Fit"],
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
        """Generate filename for shirt product image"""
        return f"custom_shirt_{sku.lower()}.png"
    
    def validate_product_data(self, product_data: Dict[str, Any]) -> bool:
        """Validate shirt product data"""
        required_fields = ["name", "regular_price", "description", "sku"]
        
        for field in required_fields:
            if field not in product_data or not product_data[field]:
                logger.error(f"Missing required field for shirt: {field}")
                return False
        
        # Validate price is reasonable for shirts
        try:
            price = float(product_data["regular_price"])
            if price < 15.0 or price > 100.0:
                logger.warning(f"Shirt price may be outside normal range: ${price}")
        except (ValueError, TypeError):
            logger.error("Invalid price format for shirt")
            return False
        
        return True
    
    def _generate_product_name(self, prompt: str) -> str:
        """Generate concise product name from prompt"""
        # Clean and shorten the prompt for the product name
        cleaned_prompt = prompt.strip()
        if len(cleaned_prompt) > 30:
            cleaned_prompt = cleaned_prompt[:27] + "..."
        return f"Custom Art Design"
    
    def _generate_sku(self, user_name: str) -> str:
        """Generate unique SKU for shirt"""
        import time
        timestamp = int(time.time()) % 10000
        clean_username = ''.join(c for c in user_name if c.isalnum())[:8]
        return f"{self.product_configuration.sku_prefix}{clean_username.upper()}{timestamp:04d}"