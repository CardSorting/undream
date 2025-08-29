"""
Base Product Factory - Abstract base class for all product types
Follows Strategy Pattern for extensible product creation
Enhanced with SEO optimization using Gemini AI
"""
import logging
import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass
from ..intelligent_title_service import IntelligentTitleService

logger = logging.getLogger(__name__)

@dataclass
class ProductConfiguration:
    """Product configuration data class"""
    name: str
    price: str
    category: str
    filename_prefix: str
    sku_prefix: str
    description_template: str
    short_description_template: str
    max_name_length: int = 50
    stock_quantity: int = 1
    shipping_class: str = "standard"

class BaseProductFactory(ABC):
    """
    Abstract base class for product factories
    Implements Template Method pattern with customizable behavior
    """
    
    def __init__(self):
        """Initialize base product factory"""
        self.sku_counters = {}  # Track SKU counters per user
        self._seo_service = None  # Lazy initialization for SEO service
        self._intelligent_title_service = None  # Lazy initialization for intelligent title service
    
    @property
    @abstractmethod
    def product_configuration(self) -> ProductConfiguration:
        """Return product configuration - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_product_type_key(self) -> str:
        """Return the product type key - must be implemented by subclasses"""
        pass
    
    def _get_seo_service(self):
        """Lazy initialization of SEO service"""
        if self._seo_service is None:
            try:
                from services.seo_optimization_service import SEOOptimizationService
                self._seo_service = SEOOptimizationService()
                logger.info("SEO optimization service initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize SEO service: {e}")
                self._seo_service = False  # Mark as failed to avoid retries
        return self._seo_service if self._seo_service is not False else None
    
    def _get_intelligent_title_service(self):
        """Lazy initialization of intelligent title service"""
        if self._intelligent_title_service is None:
            try:
                self._intelligent_title_service = IntelligentTitleService()
                logger.info("Intelligent title service initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize intelligent title service: {e}")
                self._intelligent_title_service = False  # Mark as failed to avoid retries
        return self._intelligent_title_service if self._intelligent_title_service is not False else None
    
    def create_product_data(self, 
                           prompt: str,
                           user_name: str,
                           user_id: int,
                           description: str,
                           tags: List[Dict[str, str]],
                           images_data: Optional[List[Dict[str, Any]]] = None,
                           enhanced_metadata: Optional[Dict[str, Any]] = None,
                           precomputed_seo: Optional[Dict[str, Any]] = None,
                           discord_username: Optional[str] = None) -> Dict[str, Any]:
        """
        Template method for creating product data with SEO optimization
        Common structure with customizable components
        """
        config = self.product_configuration
        
        # Generate SEO-optimized content with error handling
        seo_content = self._generate_seo_optimized_content(prompt, enhanced_metadata, config.price, precomputed_seo)
        
        # Ensure seo_content is a dictionary (defensive programming)
        if not isinstance(seo_content, dict):
            logger.warning(f"SEO content generation failed, using fallback. Got: {type(seo_content)}")
            seo_content = {}
        
        # Generate product components using SEO content with detailed logging
        try:
            logger.info(f"Generating product components for {self.get_product_type_key()}: seo_content type={type(seo_content)}")
            
            product_name = seo_content.get("title", self.generate_product_name(prompt, enhanced_metadata))
            logger.info(f"Product name generated: {product_name}")
            
            product_sku = self.generate_sku(user_id, user_name)
            logger.info(f"Product SKU generated: {product_sku}")
            
            short_description = seo_content.get("short_description", self.generate_short_description(prompt))
            logger.info(f"Short description generated: {len(short_description) if short_description else 0} chars")
            
            seo_description = seo_content.get("long_description", description)
            logger.info(f"SEO description generated: {len(seo_description) if seo_description else 0} chars")
            
            seo_tags = self._merge_seo_tags(tags, seo_content.get("product_tags", []))
            logger.info(f"SEO tags merged: {len(seo_tags)} tags")
            
            meta_data = self.generate_meta_data(user_id, user_name, prompt, enhanced_metadata or {}, discord_username)
            logger.info(f"Meta data generated: {len(meta_data)} items")
            
        except Exception as e:
            logger.error(f"Error generating product components: {e}")
            logger.error(f"seo_content = {seo_content}")
            logger.error(f"enhanced_metadata = {enhanced_metadata}")
            raise
        
        # Add SEO metadata
        if seo_content.get("meta_keywords"):
            meta_data.append({
                "key": "_seo_keywords",
                "value": ",".join(seo_content["meta_keywords"])
            })
        
        if seo_content.get("alt_text"):
            meta_data.append({
                "key": "_seo_alt_text",
                "value": seo_content["alt_text"]
            })
        
        if seo_content.get("seo_slug"):
            meta_data.append({
                "key": "_seo_slug",
                "value": seo_content["seo_slug"]
            })
        
        # Create base product data structure
        product_data = {
            "name": product_name,
            "sku": product_sku,
            "type": "simple",
            "regular_price": config.price,
            "description": seo_description,
            "short_description": short_description,
            "categories": [{"name": config.category}],
            "tags": seo_tags,
            "images": images_data or [],
            "manage_stock": True,
            "stock_quantity": config.stock_quantity,
            "in_stock": True,
            "status": "publish",
            "shipping_class": config.shipping_class,
            "meta_data": meta_data
        }
        
        # Allow subclasses to customize the product data
        product_data = self.customize_product_data(product_data, prompt, enhanced_metadata)
        
        logger.info(f"Created SEO-optimized {self.get_product_type_key()} product: {product_name}")
        return product_data
    
    def _generate_seo_optimized_content(self, prompt: str, enhanced_metadata: Optional[Dict[str, Any]], 
                                       price: str, precomputed_seo: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate SEO-optimized content using Gemini AI or pre-computed content"""
        # If we have pre-computed SEO content, use it directly
        if precomputed_seo and isinstance(precomputed_seo, dict):
            logger.info(f"Using pre-computed SEO content for {self.get_product_type_key()}")
            return precomputed_seo
        
        # Skip SEO optimization in product factories to prevent collisions
        # SEO optimization should be handled at a higher level (sync queue)
        logger.info(f"Skipping SEO optimization in product factory for {self.get_product_type_key()} to prevent collisions")
        return {}
    
    def _merge_seo_tags(self, existing_tags: List[Dict[str, str]], seo_tags: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Merge existing tags with SEO-optimized tags"""
        merged_tags = existing_tags.copy()
        
        # Convert to set of tag names for deduplication
        existing_tag_names = {tag.get("name", "").lower() for tag in existing_tags}
        
        # Add SEO tags that don't already exist
        for seo_tag in seo_tags:
            if isinstance(seo_tag, str):
                tag_name = seo_tag
            else:
                tag_name = seo_tag.get("name", "")
            
            if tag_name and tag_name.lower() not in existing_tag_names:
                merged_tags.append({"name": tag_name})
                existing_tag_names.add(tag_name.lower())
        
        return merged_tags
    
    def generate_product_name(self, prompt: str, enhanced_metadata: Optional[Dict[str, Any]] = None, user_context: Optional[Dict[str, Any]] = None) -> str:
        """Generate sophisticated AI-powered product name using intelligent title service"""
        config = self.product_configuration
        
        # Use intelligent title service for sophisticated title generation
        intelligent_service = self._get_intelligent_title_service()
        if intelligent_service:
            try:
                sophisticated_title = intelligent_service.generate_sophisticated_title(
                    product_type=self.get_product_type_key(),
                    base_name=config.name,
                    enhanced_metadata=enhanced_metadata,
                    user_context=user_context,
                    original_prompt=prompt  # Pass the original prompt for AI rewriting
                )
                logger.info(f"Generated sophisticated title: {sophisticated_title}")
                # Sanitize the title to remove special characters
                sanitized_title = self._sanitize_product_name(sophisticated_title)
                return sanitized_title
            except Exception as e:
                logger.error(f"Error generating sophisticated title: {e}")
        
        # Enhanced fallback using metadata analysis
        if enhanced_metadata:
            style_title = self._generate_style_based_title(enhanced_metadata)
            if style_title:
                fallback_title = f"{config.name} - {style_title}"
                return self._sanitize_product_name(fallback_title)
        
        # Final fallback to clean, simple title
        fallback_title = f"{config.name} - Designer Collection"
        return self._sanitize_product_name(fallback_title)
    
    def _generate_style_based_title(self, enhanced_metadata: Dict[str, Any]) -> Optional[str]:
        """Generate elegant title based on enhanced metadata"""
        try:
            # Extract style and mood information
            style = enhanced_metadata.get('style', '').strip()
            mood = enhanced_metadata.get('mood', '').strip()
            colors = enhanced_metadata.get('dominant_colors', [])
            
            # Define style mappings for elegant titles
            style_mappings = {
                'fantasy': 'Fantasy Art Collection',
                'abstract': 'Abstract Art Design',
                'realistic': 'Realistic Art Series',
                'cartoon': 'Cartoon Style Design',
                'anime': 'Anime Art Collection',
                'vintage': 'Vintage Style Design',
                'modern': 'Modern Art Series',
                'minimalist': 'Minimalist Design',
                'geometric': 'Geometric Art Pattern',
                'landscape': 'Landscape Art Series',
                'portrait': 'Portrait Art Collection',
                'nature': 'Nature-Inspired Design',
                'urban': 'Urban Art Style',
                'retro': 'Retro Design Collection',
                'digital': 'Digital Art Series',
                'watercolor': 'Watercolor Style',
                'oil painting': 'Oil Painting Style',
                'pop art': 'Pop Art Collection'
            }
            
            # Try to match style first
            if style and style.lower() in style_mappings:
                return style_mappings[style.lower()]
            
            # Try partial matches for style
            for key, value in style_mappings.items():
                if key in style.lower():
                    return value
            
            # Try mood-based titles
            mood_mappings = {
                'dramatic': 'Dramatic Art Series',
                'peaceful': 'Peaceful Design Collection',
                'energetic': 'Dynamic Art Design',
                'mysterious': 'Mysterious Art Collection',
                'bright': 'Vibrant Art Series',
                'dark': 'Dark Art Collection',
                'colorful': 'Colorful Design Series',
                'elegant': 'Elegant Art Collection',
                'bold': 'Bold Design Series',
                'serene': 'Serene Art Collection'
            }
            
            if mood and mood.lower() in mood_mappings:
                return mood_mappings[mood.lower()]
            
            # Try partial matches for mood
            for key, value in mood_mappings.items():
                if key in mood.lower():
                    return value
            
            # Color-based titles as last resort
            if colors:
                primary_color = colors[0] if isinstance(colors, list) else str(colors)
                return f"{primary_color.title()} Art Collection"
            
            return None
            
        except Exception as e:
            logger.warning(f"Error generating style-based title: {e}")
            return None
    
    def _sanitize_product_name(self, product_name: str) -> str:
        """
        Sanitize product name by removing special characters and ensuring WordPress compatibility
        
        Args:
            product_name: Original product name
            
        Returns:
            Sanitized product name safe for WordPress/WooCommerce
        """
        if not product_name:
            return "Custom Product"
        
        # Remove or replace problematic characters
        import re
        
        # Replace common special characters with safe alternatives
        replacements = {
            '"': '"',  # Smart quotes to regular quotes
            '"': '"',
            ''': "'",  # Smart apostrophes to regular apostrophes
            ''': "'",
            '–': '-',  # En dash to hyphen
            '—': '-',  # Em dash to hyphen
            '…': '...',  # Ellipsis to three dots
            '®': '(R)',  # Registered trademark
            '™': '(TM)',  # Trademark
            '©': '(C)',  # Copyright
            '°': ' degrees',  # Degree symbol
            '×': 'x',  # Multiplication symbol
            '÷': '/',  # Division symbol
            '±': '+/-',  # Plus-minus symbol
            '≤': '<=',  # Less than or equal
            '≥': '>=',  # Greater than or equal
            '≠': '!=',  # Not equal
            '≈': '~',  # Approximately equal
            '∞': 'infinity',  # Infinity symbol
            '√': 'sqrt',  # Square root
            '²': '2',  # Superscript 2
            '³': '3',  # Superscript 3
            '¼': '1/4',  # Fraction
            '½': '1/2',
            '¾': '3/4',
            '⅓': '1/3',
            '⅔': '2/3',
            '⅕': '1/5',
            '⅖': '2/5',
            '⅗': '3/5',
            '⅘': '4/5',
            '⅙': '1/6',
            '⅚': '5/6',
            '⅐': '1/7',
            '⅛': '1/8',
            '⅜': '3/8',
            '⅝': '5/8',
            '⅞': '7/8',
            '⅑': '1/9',
            '⅒': '1/10',
        }
        
        # Apply replacements
        sanitized = product_name
        for old_char, new_char in replacements.items():
            sanitized = sanitized.replace(old_char, new_char)
        
        # Remove other special characters that could cause issues
        # Keep alphanumeric, spaces, hyphens, apostrophes, quotes, parentheses, and common punctuation
        sanitized = re.sub(r'[^\w\s\-\.\,\!\?\:\;\(\)\[\]\{\}\&\|\+\=\#\@\%\*\/\\\'\"\`]', '', sanitized)
        
        # Remove excessive whitespace
        sanitized = ' '.join(sanitized.split())
        
        # Limit length to prevent issues
        if len(sanitized) > 200:
            sanitized = sanitized[:197] + "..."
        
        # Ensure it's not empty after sanitization
        if not sanitized.strip():
            return "Custom Product"
        
        logger.info(f"Sanitized product name: '{product_name}' -> '{sanitized}'")
        return sanitized.strip()
    
    def generate_sku(self, user_id: int, user_name: str) -> str:
        """
        Generate unique SKU for user using Discord user ID for stability
        
        Args:
            user_id: Discord user ID (numeric, stable identifier)
            user_name: Discord display name (for fallback readability)
        
        Returns:
            Unique SKU string
        """
        config = self.product_configuration
        
        # Primary: Use Discord user ID for stable, unique identification
        user_id_str = str(user_id)[-8:]  # Last 8 digits of user ID for brevity
        
        # Fallback: Clean display name for additional readability (truncated)
        clean_username = ''.join(c for c in user_name if c.isalnum()).upper()[:6]
        
        # Use timestamp for uniqueness to prevent duplicates across restarts
        import time
        timestamp_suffix = str(int(time.time() * 1000))[-6:]  # Last 6 digits of millisecond timestamp
        
        # Generate SKU: PREFIX_USERID_USERNAME_TIMESTAMP
        return f"{config.sku_prefix}_{user_id_str}_{clean_username}_{timestamp_suffix}"
    
    def generate_short_description(self, prompt: str) -> str:
        """Generate short description - can be overridden by subclasses"""
        config = self.product_configuration
        category_singular = config.category.rstrip('s').lower()
        
        truncated_prompt = prompt[:100]
        if len(prompt) > 100:
            truncated_prompt += "..."
        
        return config.short_description_template.format(
            category=category_singular,
            prompt=truncated_prompt
        )
    
    def generate_meta_data(self, user_id: int, user_name: str, prompt: str, 
                          enhanced_metadata: Dict[str, Any], 
                          discord_username: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Generate meta data - can be extended by subclasses
        
        Args:
            user_id: Discord user ID (numeric)
            user_name: Discord display name (nickname)
            prompt: Original image prompt
            enhanced_metadata: Enhanced image metadata
            discord_username: Actual Discord username (@username) if available
        """
        meta_data = [
            {"key": "_discord_user_id", "value": str(user_id)},
            {"key": "_discord_display_name", "value": user_name},
            {"key": "_original_prompt", "value": prompt},
            {"key": "_creation_date", "value": datetime.now().isoformat()},
            {"key": "_product_type", "value": self.get_product_type_key()}
        ]
        
        # Add actual Discord username if available for complete user identification
        if discord_username:
            meta_data.append({
                "key": "_discord_username",
                "value": discord_username
            })
        
        # Add enhanced metadata if available
        if enhanced_metadata:
            if enhanced_metadata.get('detected_style'):
                meta_data.append({
                    "key": "_detected_style",
                    "value": enhanced_metadata['detected_style']
                })
            if enhanced_metadata.get('dominant_colors'):
                meta_data.append({
                    "key": "_dominant_colors",
                    "value": ','.join(enhanced_metadata['dominant_colors'])
                })
            if enhanced_metadata.get('mood'):
                meta_data.append({
                    "key": "_detected_mood",
                    "value": enhanced_metadata['mood']
                })
        
        return meta_data
    
    def customize_product_data(self, product_data: Dict[str, Any], prompt: str, 
                              enhanced_metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Hook for subclasses to customize product data
        Override this method to add product-specific customizations
        """
        return product_data
    
    def get_product_filename(self, sku: str) -> str:
        """Get filename for product image"""
        config = self.product_configuration
        return f"{config.filename_prefix}_{sku}.png"
    
    def validate_product_data(self, product_data: Dict[str, Any]) -> bool:
        """Validate product data - can be extended by subclasses"""
        required_fields = ['name', 'sku', 'regular_price', 'description']
        return all(field in product_data for field in required_fields)