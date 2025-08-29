"""
Description Generator - Creates rich product descriptions
Follows Single Responsibility Principle for description generation
"""
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class DescriptionGenerator:
    """
    Generates enhanced product descriptions for WooCommerce products
    Follows Single Responsibility Principle - only handles description generation
    """
    
    def __init__(self):
        """Initialize description generator"""
        pass
    
    def generate_playmat_description(self, 
                                   prompt: str, 
                                   user_name: str, 
                                   enhanced_metadata: Dict[str, Any],
                                   image_base64: Optional[str] = None) -> str:
        """
        Generate enhanced product description for playmat
        
        Args:
            prompt: Original image prompt
            user_name: Discord user name
            enhanced_metadata: Enhanced metadata from analyzer
            image_base64: Optional base64 image data for embedding
            
        Returns:
            Rich HTML product description
        """
        # Extract metadata insights
        style = enhanced_metadata.get('detected_style', 'unique artistic')
        colors = enhanced_metadata.get('dominant_colors', [])
        mood = enhanced_metadata.get('detected_mood', 'captivating')
        
        # Build color description
        color_desc = ""
        if colors:
            if len(colors) == 1:
                color_desc = f"featuring rich {colors[0]} tones"
            elif len(colors) == 2:
                color_desc = f"with beautiful {colors[0]} and {colors[1]} colors"
            else:
                color_desc = f"showcasing vibrant {', '.join(colors[:-1])}, and {colors[-1]} hues"
        
        # Create description
        description = f"""
<div class="product-description">
    <h3>🎨 Premium Custom Art Playmat</h3>
    
    <div class="artwork-details">
        <h4>Artwork Details</h4>
        <p><strong>Style:</strong> {style.title() if style else 'Unique artistic'} design {color_desc}</p>
        <p><strong>Mood:</strong> {mood.title() if mood else 'Captivating'} atmosphere</p>
        <p><strong>Created by:</strong> {user_name}</p>
    </div>
    
    <div class="product-features">
        <h4>✨ Premium Features</h4>
        <ul>
            <li><strong>High-Quality Print:</strong> Vibrant colors that won't fade</li>
            <li><strong>Durable Material:</strong> Professional gaming-grade surface</li>
            <li><strong>Perfect Size:</strong> Standard playmat dimensions</li>
            <li><strong>Smooth Texture:</strong> Optimal for card play</li>
            <li><strong>Unique Design:</strong> One-of-a-kind custom artwork</li>
        </ul>
    </div>
    
    <div class="specifications">
        <h4>📏 Specifications</h4>
        <ul>
            <li><strong>Size:</strong> 24" x 14" (61cm x 36cm)</li>
            <li><strong>Material:</strong> Premium fabric surface with rubber backing</li>
            <li><strong>Thickness:</strong> 3mm for optimal comfort</li>
            <li><strong>Care:</strong> Easy to clean with damp cloth</li>
        </ul>
    </div>
    
    <div class="perfect-for">
        <h4>🎯 Perfect For</h4>
        <ul>
            <li>Trading Card Games (TCG)</li>
            <li>Board Game Sessions</li>
            <li>Desk Protection</li>
            <li>Gaming Setup Enhancement</li>
            <li>Collector Display</li>
        </ul>
    </div>
</div>
"""
        
        # Add embedded image if base64 provided
        if image_base64:
            description += f"""
<div class="embedded-preview" style="text-align: center; margin: 20px 0;">
    <h4>🖼️ Artwork Preview</h4>
    <img src="data:image/png;base64,{image_base64}" 
         alt="Custom playmat artwork preview" 
         style="max-width: 100%; height: auto; border: 2px solid #ddd; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
</div>
"""
        
        return description
    
    def generate_atc_description(self, 
                               prompt: str, 
                               user_name: str, 
                               enhanced_metadata: Dict[str, Any],
                               image_base64: Optional[str] = None) -> str:
        """
        Generate enhanced product description for Artist Trading Card
        
        Args:
            prompt: Original image prompt
            user_name: Discord user name
            enhanced_metadata: Enhanced metadata from analyzer
            image_base64: Optional base64 image data for embedding
            
        Returns:
            Rich HTML product description
        """
        # Extract metadata insights
        style = enhanced_metadata.get('detected_style', 'unique artistic')
        colors = enhanced_metadata.get('dominant_colors', [])
        mood = enhanced_metadata.get('detected_mood', 'captivating')
        
        # Build color description
        color_desc = ""
        if colors:
            if len(colors) == 1:
                color_desc = f"featuring rich {colors[0]} tones"
            elif len(colors) == 2:
                color_desc = f"with beautiful {colors[0]} and {colors[1]} colors"
            else:
                color_desc = f"showcasing vibrant {', '.join(colors[:-1])}, and {colors[-1]} hues"
        
        # Create description
        description = f"""
<div class="product-description atc-description">
    <h3>🎨 Premium Artist Trading Card</h3>
    
    <div class="artwork-details">
        <h4>Artwork Details</h4>
        <p><strong>Style:</strong> {style.title() if style else 'Unique artistic'} design {color_desc}</p>
        <p><strong>Mood:</strong> {mood.title() if mood else 'Captivating'} atmosphere</p>
        <p><strong>Artist:</strong> {user_name}</p>
    </div>
    
    <div class="product-features">
        <h4>✨ Premium Features</h4>
        <ul>
            <li><strong>High-Quality Print:</strong> Professional-grade color reproduction</li>
            <li><strong>Premium Cardstock:</strong> Thick, durable trading card material</li>
            <li><strong>Standard ATC Size:</strong> Official 2.5" x 3.5" dimensions</li>
            <li><strong>Collectible Quality:</strong> Museum-grade archival printing</li>
            <li><strong>Unique Design:</strong> One-of-a-kind custom artwork</li>
        </ul>
    </div>
    
    <div class="specifications">
        <h4>📏 Specifications</h4>
        <ul>
            <li><strong>Size:</strong> 2.5" x 3.5" (6.4cm x 8.9cm)</li>
            <li><strong>Material:</strong> 350gsm premium cardstock</li>
            <li><strong>Finish:</strong> Satin finish for optimal viewing</li>
            <li><strong>Durability:</strong> Fade-resistant inks</li>
        </ul>
    </div>
    
    <div class="perfect-for">
        <h4>🎯 Perfect For</h4>
        <ul>
            <li>Art Trading Card Collections</li>
            <li>Custom Card Games</li>
            <li>Artist Portfolio Pieces</li>
            <li>Gift Cards & Keepsakes</li>
            <li>Miniature Art Display</li>
        </ul>
    </div>
    
    <div class="atc-info">
        <h4>📚 About Artist Trading Cards</h4>
        <p>Artist Trading Cards (ATCs) are miniature works of art that are traded around the world. 
        Each card is unique and represents a small canvas for creative expression. This custom ATC 
        features your personalized artwork, making it a perfect addition to any collection or a 
        thoughtful gift for art enthusiasts.</p>
    </div>
</div>
"""
        
        # Add embedded image if base64 provided
        if image_base64:
            description += f"""
<div class="embedded-preview" style="text-align: center; margin: 20px 0;">
    <h4>🖼️ Artwork Preview</h4>
    <img src="data:image/png;base64,{image_base64}" 
         alt="Custom Artist Trading Card artwork preview" 
         style="max-width: 100%; height: auto; border: 2px solid #ddd; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
</div>
"""
        
        return description
    
    def generate_description(self, 
                           product_type: str,
                           prompt: str, 
                           user_name: str, 
                           enhanced_metadata: Dict[str, Any],
                           image_base64: Optional[str] = None) -> str:
        """
        Generate product description based on type
        
        Args:
            product_type: Type of product (playmat, atc, mug, shirt, etc.)
            prompt: Original image prompt
            user_name: Discord user name
            enhanced_metadata: Enhanced metadata from analyzer
            image_base64: Optional base64 image data for embedding
            
        Returns:
            Rich HTML product description
        """
        if product_type == "atc":
            return self.generate_atc_description(prompt, user_name, enhanced_metadata, image_base64)
        elif product_type == "playmat":
            return self.generate_playmat_description(prompt, user_name, enhanced_metadata, image_base64)
        else:
            # Generate generic product description for other product types
            return self.generate_generic_description(product_type, prompt, user_name, enhanced_metadata, image_base64)
    
    def generate_generic_description(self, 
                                   product_type: str,
                                   prompt: str, 
                                   user_name: str, 
                                   enhanced_metadata: Dict[str, Any],
                                   image_base64: Optional[str] = None) -> str:
        """
        Generate generic product description for any product type
        
        Args:
            product_type: Type of product (mug, shirt, hoodie, etc.)
            prompt: Original image prompt
            user_name: Discord user name
            enhanced_metadata: Enhanced metadata from analyzer
            image_base64: Optional base64 image data for embedding
            
        Returns:
            Rich HTML product description tailored to the product type
        """
        # Product type specific details
        product_details = {
            "mug": {
                "name": "Coffee Mug",
                "features": [
                    "11oz ceramic coffee mug with premium printing",
                    "Dishwasher and microwave safe",
                    "Comfortable C-handle for easy gripping",
                    "Vibrant, fade-resistant colors that last",
                    "Perfect for hot or cold beverages"
                ],
                "use_cases": [
                    "Daily coffee or tea enjoyment",
                    "Office desk accessory",
                    "Gift for friends and family",
                    "Kitchen decor accent piece"
                ]
            },
            "shirt": {
                "name": "T-Shirt",
                "features": [
                    "100% premium cotton construction",
                    "Soft, comfortable fit for all-day wear",
                    "High-quality DTG printing technology",
                    "Pre-shrunk fabric for lasting fit",
                    "Available in multiple sizes"
                ],
                "use_cases": [
                    "Casual everyday wear",
                    "Gaming events and conventions",
                    "Gifts for enthusiasts",
                    "Personal style expression"
                ]
            },
            "hoodie": {
                "name": "Hoodie",
                "features": [
                    "Premium cotton-polyester blend material",
                    "Cozy fleece lining for warmth",
                    "Adjustable drawstring hood",
                    "Front kangaroo pocket",
                    "High-quality printing that won't crack or fade"
                ],
                "use_cases": [
                    "Cool weather comfort",
                    "Casual streetwear style",
                    "Gaming lounge wear",
                    "Statement fashion piece"
                ]
            },
            "phone_case": {
                "name": "Phone Case",
                "features": [
                    "Durable TPU material for device protection",
                    "Precise cutouts for all ports and buttons",
                    "Slim profile maintains device aesthetics",
                    "Scratch and impact resistant",
                    "Easy snap-on installation"
                ],
                "use_cases": [
                    "Daily device protection",
                    "Personal style showcase",
                    "Gift for tech enthusiasts",
                    "Professional accessory"
                ]
            },
            "notebook": {
                "name": "Notebook",
                "features": [
                    "120 pages of high-quality lined paper",
                    "Durable cover with premium printing",
                    "Perfect bound construction",
                    "Compact 5.5\" x 8.5\" size",
                    "Smooth writing surface"
                ],
                "use_cases": [
                    "Note-taking and journaling",
                    "Creative writing and sketching",
                    "Professional meetings",
                    "Student academic work"
                ]
            },
            "pinback_button": {
                "name": "Pinback Button",
                "features": [
                    "1.25 inch diameter button",
                    "High-quality mylar surface",
                    "Strong metal pin back",
                    "Scratch and fade resistant",
                    "Professional button press construction"
                ],
                "use_cases": [
                    "Backpack and jacket decoration",
                    "Convention trading and collecting",
                    "Personal flair expression",
                    "Gift and promotional items"
                ]
            },
            "sweatshirt": {
                "name": "Sweatshirt",
                "features": [
                    "Premium cotton-polyester blend material",
                    "Soft fleece interior for comfort",
                    "Ribbed cuffs and waistband",
                    "Classic crew neck design",
                    "Durable construction for lasting wear"
                ],
                "use_cases": [
                    "Casual everyday comfort",
                    "Layering for cool weather",
                    "Athletic and leisure activities",
                    "Relaxed weekend wear"
                ]
            },
            "sticker": {
                "name": "Sticker",
                "features": [
                    "High-quality vinyl material",
                    "Weather-resistant and waterproof",
                    "Strong adhesive backing",
                    "UV-resistant inks prevent fading",
                    "Easy peel and stick application"
                ],
                "use_cases": [
                    "Laptop and device decoration",
                    "Car window and bumper display",
                    "Water bottle personalization",
                    "Creative project enhancement"
                ]
            },
            "business_card": {
                "name": "Business Card",
                "features": [
                    "Premium 16pt cardstock material",
                    "Professional matte or gloss finish",
                    "Standard 3.5\" x 2\" size",
                    "High-resolution printing quality",
                    "Rounded corners available"
                ],
                "use_cases": [
                    "Professional networking events",
                    "Business contact sharing",
                    "Creative portfolio showcase",
                    "Personal branding tool"
                ]
            },
            "instant_film": {
                "name": "Instant Film Print",
                "features": [
                    "Vintage-style instant photo format",
                    "High-quality photographic paper",
                    "Classic square format design",
                    "Vibrant color reproduction",
                    "Nostalgic aesthetic appeal"
                ],
                "use_cases": [
                    "Retro photo collection",
                    "Gift for photography enthusiasts",
                    "Vintage home decoration",
                    "Creative display projects"
                ]
            }
        }
        
        # Get product details or use generic defaults
        details = product_details.get(product_type, {
            "name": product_type.replace("_", " ").title(),
            "features": [
                "High-quality custom printing",
                "Durable construction materials",
                "Professional manufacturing standards",
                "Vibrant, long-lasting colors",
                "Unique artistic design"
            ],
            "use_cases": [
                "Personal collection item",
                "Gift for enthusiasts",
                "Home or office decoration",
                "Style expression piece"
            ]
        })
        
        # Extract metadata safely
        style = enhanced_metadata.get('detected_style', 'Custom Art').title() if enhanced_metadata.get('detected_style') else 'Custom Art'
        colors = enhanced_metadata.get('detected_colors', [])
        mood = enhanced_metadata.get('detected_mood', 'Artistic').title() if enhanced_metadata.get('detected_mood') else 'Artistic'
        keywords = enhanced_metadata.get('keywords', [])
        
        # Build color description
        color_desc = ""
        if colors and len(colors) > 0:
            if len(colors) == 1:
                color_desc = f" featuring beautiful {colors[0]} tones"
            elif len(colors) == 2:
                color_desc = f" featuring {colors[0]} and {colors[1]} color palette"
            else:
                color_desc = f" featuring rich {', '.join(colors[:3])} color scheme"
        
        # Build keyword tags
        keyword_tags = ""
        if keywords and len(keywords) > 0:
            keyword_tags = f"<p><strong>Tags:</strong> {', '.join(keywords[:8])}</p>"
        
        # Create the HTML description
        description = f"""
<div style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <h2 style="color: #2c5aa0; margin-bottom: 15px;">Premium Custom {details['name']}</h2>
    
    <p style="font-size: 16px; margin-bottom: 20px;">
        Showcase your unique style with this exclusive custom {details['name'].lower()} featuring 
        stunning artwork inspired. This {style.lower()} design{color_desc} 
        brings a {mood.lower()} aesthetic that's perfect for expressing your personality.
    </p>
    
    <h3 style="color: #2c5aa0; margin-bottom: 10px;">Product Features:</h3>
    <ul style="margin-bottom: 20px;">
"""
        
        # Add product-specific features
        for feature in details['features']:
            description += f"        <li>{feature}</li>\n"
        
        description += f"""    </ul>
    
    <h3 style="color: #2c5aa0; margin-bottom: 10px;">Perfect For:</h3>
    <ul style="margin-bottom: 20px;">
"""
        
        # Add use cases
        for use_case in details['use_cases']:
            description += f"        <li>{use_case}</li>\n"
        
        description += f"""    </ul>
    
    <div style="background-color: #f8f9fa; padding: 15px; border-radius: 8px; margin: 20px 0;">
        <h4 style="color: #2c5aa0; margin-bottom: 10px;">About This Design</h4>
        <p>Created by {user_name}, this original artwork
        in a {style.lower()} style. Each {details['name'].lower()} is carefully crafted to ensure 
        the highest quality and attention to detail.</p>
    </div>
    
    {keyword_tags}
    
    <p style="margin-top: 20px; font-style: italic; color: #666;">
        Order now and add this unique piece to your collection. Each item is made to order 
        with premium materials and professional printing techniques.
    </p>
"""

        # Add base64 image if available
        if image_base64:
            description += f"""
    <div style="text-align: center; margin: 20px 0;">
        <img src="data:image/png;base64,{image_base64}" 
             alt="Custom {details['name']} Design Preview" 
             style="max-width: 400px; height: auto; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);" />
    </div>
"""
        
        description += "</div>"
        
        return description