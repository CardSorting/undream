"""
SEO Fallback Provider - Single Responsibility: Fallback content generation
Provides reliable fallback SEO content when AI services fail or return invalid data
"""
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class SEOFallbackProvider:
    """
    Generates fallback SEO content when primary AI services fail
    Single Responsibility: Reliable fallback content generation only
    """
    
    def __init__(self):
        """Initialize fallback provider with product-specific templates"""
        self.product_templates = {
            "playmat": {
                "title_template": "Custom Gaming Playmat - {theme}",
                "short_description": "Premium custom gaming playmat with high-quality rubber base and smooth cloth surface for optimal gaming experience.",
                "long_description_template": "<h3>Premium Custom Gaming Playmat</h3><p>Experience superior gaming with our custom playmat featuring original artwork inspired by '{prompt}'. Built with professional-grade materials including a non-slip rubber base and smooth cloth surface.</p><ul><li>Non-slip rubber base for stability</li><li>Smooth cloth surface for card play</li><li>Stitched edges for durability</li><li>Machine washable</li></ul>",
                "base_keywords": ["gaming playmat", "custom playmat", "tabletop gaming", "card game mat", "rubber base playmat"],
                "base_tags": [{"name": "Gaming Playmat"}, {"name": "Custom Art"}, {"name": "High Quality"}],
                "alt_text_template": "Custom gaming playmat design featuring {theme}"
            },
            "atc": {
                "title_template": "Artist Trading Card - {theme}",
                "short_description": "Premium artist trading card featuring original custom artwork. Perfect for collectors and trading card enthusiasts.",
                "long_description_template": "<h3>Premium Artist Trading Card</h3><p>Collectible artist trading card with original artwork inspired by '{prompt}'. High-quality print on premium cardstock.</p><ul><li>Standard ATC size (2.5\" x 3.5\")</li><li>Premium cardstock</li><li>Collectible quality</li><li>Original artwork</li></ul>",
                "base_keywords": ["artist trading card", "ATC", "collectible card", "custom art card"],
                "base_tags": [{"name": "Artist Trading Card"}, {"name": "Collectible"}, {"name": "Custom Art"}],
                "alt_text_template": "Artist trading card featuring {theme}"
            },
            "shirt": {
                "title_template": "Custom T-Shirt - {theme}",
                "short_description": "Premium custom t-shirt with high-quality print and comfortable cotton blend fabric.",
                "long_description_template": "<h3>Premium Custom T-Shirt</h3><p>Comfortable custom t-shirt featuring original artwork inspired by '{prompt}'. Made with quality cotton blend for lasting comfort and durability.</p><ul><li>100% cotton or cotton blend</li><li>High-quality print</li><li>Pre-shrunk fabric</li><li>Multiple sizes available</li></ul>",
                "base_keywords": ["custom t-shirt", "printed shirt", "graphic tee", "cotton shirt"],
                "base_tags": [{"name": "Custom T-Shirt"}, {"name": "Apparel"}, {"name": "Cotton"}],
                "alt_text_template": "Custom t-shirt design featuring {theme}"
            },
            "hoodie": {
                "title_template": "Custom Hoodie - {theme}",
                "short_description": "Premium custom hoodie with high-quality print and cozy fleece interior.",
                "long_description_template": "<h3>Premium Custom Hoodie</h3><p>Warm and comfortable custom hoodie featuring original artwork inspired by '{prompt}'. Made with quality fleece for ultimate comfort.</p><ul><li>Soft fleece interior</li><li>Adjustable drawstring hood</li><li>Kangaroo pocket</li><li>High-quality print</li></ul>",
                "base_keywords": ["custom hoodie", "printed hoodie", "fleece hoodie", "graphic sweatshirt"],
                "base_tags": [{"name": "Custom Hoodie"}, {"name": "Apparel"}, {"name": "Fleece"}],
                "alt_text_template": "Custom hoodie design featuring {theme}"
            }
        }
        
        self.theme_extractors = {
            "colors": ["red", "blue", "green", "yellow", "purple", "black", "white", "gold", "silver", "pink"],
            "styles": ["fantasy", "sci-fi", "nature", "abstract", "vintage", "modern", "artistic", "minimalist"],
            "subjects": ["dragon", "forest", "space", "ocean", "mountain", "city", "warrior", "magic", "crystal"]
        }
    
    def generate_fallback_content(self, product_type: str, original_prompt: str, user_name: str = "") -> Dict[str, Any]:
        """
        Generate comprehensive fallback SEO content
        
        Args:
            product_type: Type of product (playmat, atc, shirt, etc.)
            original_prompt: Original user prompt for theming
            user_name: Username for personalization (optional)
            
        Returns:
            Complete SEO content dictionary
        """
        try:
            # Get product template or use playmat as default
            template = self.product_templates.get(product_type, self.product_templates["playmat"])
            
            # Extract theme from prompt
            theme = self._extract_theme(original_prompt)
            
            # Generate title
            title = template["title_template"].format(theme=theme)
            if len(title) > 70:  # SEO title length limit
                title = f"Custom {product_type.replace('_', ' ').title()} - {theme[:30]}"
            
            # Generate descriptions
            short_description = template["short_description"]
            long_description = template["long_description_template"].format(prompt=original_prompt[:100])
            
            # Generate keywords
            meta_keywords = self._generate_fallback_keywords(template["base_keywords"], theme, product_type)
            
            # Generate product tags
            product_tags = template["base_tags"].copy()
            theme_tags = self._generate_theme_tags(theme)
            product_tags.extend(theme_tags)
            
            # Generate alt text
            alt_text = template["alt_text_template"].format(theme=theme)
            if len(alt_text) > 125:  # Alt text length limit
                alt_text = f"Custom {product_type} featuring {theme[:50]}"
            
            # Generate SEO slug
            seo_slug = self._generate_seo_slug(product_type, theme)
            
            # Extract focus keyword from theme
            focus_keyword = self._extract_focus_keyword(theme, product_type)
            
            # Add power words to title
            power_word = self._get_power_word(product_type)
            enhanced_title = f"{focus_keyword} {power_word} {product_type.replace('_', ' ').title()}"
            if len(enhanced_title) > 60:
                enhanced_title = f"{focus_keyword} {power_word} {product_type.title()}"
            
            # Enhance short description with focus keyword
            enhanced_short = f"{focus_keyword} - {short_description}"
            if len(enhanced_short) > 160:
                enhanced_short = f"{focus_keyword} {product_type} with premium quality and custom design."
            
            # Calculate keyword density for content (aim for 1%)
            word_count = len(long_description.split())
            keyword_density = "1.0" if word_count > 100 else "1.5"
            
            # Enhanced URL slug with focus keyword
            enhanced_slug = self._generate_enhanced_slug(focus_keyword, product_type)
            
            fallback_content = {
                "focus_keyword": focus_keyword,
                "title": enhanced_title,
                "short_description": enhanced_short,
                "long_description": long_description,
                "meta_keywords": [focus_keyword] + meta_keywords,
                "product_tags": product_tags[:8],
                "alt_text": f"{focus_keyword} {alt_text}",
                "seo_slug": enhanced_slug,
                "keyword_density": keyword_density,
                "power_words_used": [power_word],
                "url_length": len(enhanced_slug)
            }
            
            logger.info(f"Generated fallback SEO content for {product_type} with theme '{theme}'")
            return fallback_content
            
        except Exception as e:
            logger.error(f"Error generating fallback content: {e}")
            return self._get_minimal_fallback(product_type, original_prompt)
    
    def _extract_theme(self, prompt: str) -> str:
        """Extract main theme from user prompt"""
        prompt_lower = prompt.lower()
        
        # Look for colors
        for color in self.theme_extractors["colors"]:
            if color in prompt_lower:
                return f"{color} themed"
        
        # Look for styles
        for style in self.theme_extractors["styles"]:
            if style in prompt_lower or style.replace("-", " ") in prompt_lower:
                return f"{style} style"
        
        # Look for subjects
        for subject in self.theme_extractors["subjects"]:
            if subject in prompt_lower:
                return f"{subject} design"
        
        # Extract first meaningful words as theme
        words = [word.strip(".,!?") for word in prompt.split() if len(word) > 3]
        if words:
            if len(words) == 1:
                return f"{words[0]} themed"
            else:
                return f"{' '.join(words[:2])} design"
        
        return "unique artistic"
    
    def _generate_fallback_keywords(self, base_keywords: List[str], theme: str, product_type: str) -> List[str]:
        """Generate SEO keywords from base keywords and theme"""
        keywords = base_keywords.copy()
        
        # Add theme-based keywords
        theme_words = theme.replace(" themed", "").replace(" style", "").replace(" design", "")
        keywords.extend([
            f"{theme_words} {product_type}",
            f"custom {theme_words}",
            f"{theme_words} art"
        ])
        
        # Add commercial keywords
        keywords.extend([
            f"buy {product_type}",
            f"custom {product_type}",
            f"quality {product_type}"
        ])
        
        return list(set(keywords))[:12]  # Limit and deduplicate
    
    def _generate_theme_tags(self, theme: str) -> List[Dict[str, str]]:
        """Generate product tags based on theme"""
        tags = []
        
        # Extract key words from theme
        theme_words = theme.replace(" themed", "").replace(" style", "").replace(" design", "").split()
        
        for word in theme_words[:3]:  # Limit to 3 theme tags
            if len(word) > 2:  # Skip very short words
                tags.append({"name": word.title()})
        
        return tags
    
    def _generate_seo_slug(self, product_type: str, theme: str) -> str:
        """Generate SEO-friendly URL slug"""
        # Combine product type and theme
        slug_parts = [product_type.replace("_", "-")]
        theme_clean = theme.replace(" themed", "").replace(" style", "").replace(" design", "")
        slug_parts.extend(theme_clean.split())
        
        # Create URL-safe slug
        slug = "-".join(slug_parts)
        slug = "".join(char.lower() for char in slug if char.isalnum() or char == "-")
        slug = "-".join(part for part in slug.split("-") if part)  # Remove empty parts
        
        return slug[:50]  # Limit length
    
    def _extract_focus_keyword(self, theme: str, product_type: str) -> str:
        """Extract focus keyword from theme and product type"""
        # Clean theme and extract main concept
        theme_clean = theme.replace(" themed", "").replace(" style", "").replace(" design", "")
        words = theme_clean.split()
        
        if words:
            # Use first meaningful word as focus keyword
            focus = words[0].lower()
            if len(focus) > 2:
                return focus
        
        # Fallback to product type based focus
        focus_keywords = {
            "playmat": "gaming",
            "atc": "collectible", 
            "shirt": "custom",
            "hoodie": "comfortable",
            "phone_case": "protective",
            "mug": "ceramic",
            "notebook": "journal",
            "sticker": "vinyl",
            "pinback_button": "pin",
            "sweatshirt": "cozy",
            "business_card": "professional",
            "instant_film": "vintage"
        }
        
        return focus_keywords.get(product_type, "custom")
    
    def _get_power_word(self, product_type: str) -> str:
        """Get appropriate power word for product type"""
        power_words = {
            "playmat": "Premium",
            "atc": "Exclusive", 
            "shirt": "Amazing",
            "hoodie": "Ultimate",
            "phone_case": "Professional",
            "mug": "Perfect",
            "notebook": "Quality",
            "sticker": "Stunning",
            "pinback_button": "Best",
            "sweatshirt": "Superior",
            "business_card": "Elite",
            "instant_film": "Exceptional"
        }
        
        return power_words.get(product_type, "Premium")
    
    def _generate_enhanced_slug(self, focus_keyword: str, product_type: str) -> str:
        """Generate enhanced SEO slug with focus keyword"""
        # Create short, keyword-rich slug
        slug_parts = [focus_keyword, product_type.replace("_", "")]
        slug = "-".join(slug_parts)
        
        # Ensure URL safety and length
        slug = "".join(char.lower() for char in slug if char.isalnum() or char == "-")
        slug = "-".join(part for part in slug.split("-") if part)
        
        return slug[:45]  # Keep under 50 characters
    
    def _get_minimal_fallback(self, product_type: str, original_prompt: str) -> Dict[str, Any]:
        """Minimal fallback when all else fails"""
        return {
            "title": f"Custom {product_type.replace('_', ' ').title()}",
            "short_description": f"High-quality custom {product_type.replace('_', ' ')} with unique design.",
            "long_description": f"<p>Custom {product_type.replace('_', ' ')} featuring original artwork. High-quality materials and professional printing.</p>",
            "meta_keywords": [f"custom {product_type}", f"{product_type} design", "high quality"],
            "product_tags": [{"name": f"Custom {product_type.replace('_', ' ').title()}"}],
            "alt_text": f"Custom {product_type.replace('_', ' ')} design",
            "seo_slug": f"custom-{product_type.replace('_', '-')}"
        }
    
    def get_emergency_content(self, product_type: str = "playmat") -> Dict[str, Any]:
        """Emergency content when everything else fails"""
        return {
            "title": "Custom Art Product",
            "short_description": "High-quality custom product with unique artistic design.",
            "long_description": "<p>Premium custom product featuring original artwork and professional quality materials.</p>",
            "meta_keywords": ["custom art", "unique design", "high quality"],
            "product_tags": [{"name": "Custom Art"}],
            "alt_text": "Custom art product design",
            "seo_slug": "custom-art-product"
        }