"""
Tag Generator - Creates WooCommerce product tags
Follows Single Responsibility Principle for tag generation
"""
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class TagGenerator:
    """
    Generates WooCommerce product tags based on enhanced metadata
    Follows Single Responsibility Principle - only handles tag generation
    """
    
    def __init__(self):
        """Initialize tag generator"""
        pass
    
    def generate_product_tags(self, enhanced_metadata: Dict[str, Any], user_name: str) -> List[Dict[str, str]]:
        """
        Generate product tags based on enhanced metadata
        
        Args:
            enhanced_metadata: Enhanced metadata from analyzer
            user_name: Discord user name
            
        Returns:
            List of tag dictionaries for WooCommerce
        """
        tags = []
        
        # Style-based tags
        detected_style = enhanced_metadata.get('detected_style')
        if detected_style and detected_style != 'none':
            # Add main style tag
            tags.append({"name": f"{detected_style.title()} Style"})
            
            # Add specific style variations
            style_variations = self._get_style_variations(detected_style)
            for variation in style_variations:
                tags.append({"name": variation})
        
        # Color-based tags
        dominant_colors = enhanced_metadata.get('dominant_colors', [])
        for color in dominant_colors[:3]:  # Limit to top 3 colors
            tags.append({"name": f"{color.title()} Tones"})
        
        # Mood-based tags
        detected_mood = enhanced_metadata.get('detected_mood')
        if detected_mood and detected_mood != 'neutral':
            tags.append({"name": f"{detected_mood.title()} Mood"})
        
        # Quality tags
        tags.extend([
            {"name": "Custom Art"},
            {"name": "High Quality"},
            {"name": "Unique Design"},
            {"name": "Digital Art"}
        ])
        
        # Category-specific tags
        product_type = enhanced_metadata.get('product_type', 'playmat')
        if product_type == 'atc':
            tags.extend([
                {"name": "Artist Trading Card"},
                {"name": "Collectible"},
                {"name": "Miniature Art"},
                {"name": "Trading Card"}
            ])
        else:
            tags.extend([
                {"name": "Gaming Playmat"},
                {"name": "Card Game"},
                {"name": "Desk Mat"},
                {"name": "Gaming Accessories"}
            ])
        
        # Theme-based tags from prompt analysis
        theme_tags = self._extract_theme_tags(enhanced_metadata)
        tags.extend(theme_tags)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_tags = []
        for tag in tags:
            tag_name = tag["name"].lower()
            if tag_name not in seen:
                seen.add(tag_name)
                unique_tags.append(tag)
        
        logger.info(f"Generated {len(unique_tags)} tags for product")
        return unique_tags
    
    def _get_style_variations(self, style: str) -> List[str]:
        """
        Get style variations for a detected style
        
        Args:
            style: Main detected style
            
        Returns:
            List of style variation tags
        """
        style_map = {
            'fantasy': ['Fantasy Art', 'Magical', 'Mystical'],
            'sci-fi': ['Science Fiction', 'Futuristic', 'Space Age'],
            'anime': ['Anime Style', 'Manga', 'Japanese Art'],
            'realistic': ['Photorealistic', 'Detailed Art', 'Lifelike'],
            'abstract': ['Abstract Art', 'Modern Art', 'Contemporary'],
            'cartoon': ['Cartoon Style', 'Animated', 'Fun Art'],
            'vintage': ['Retro Style', 'Classic Art', 'Nostalgic'],
            'minimalist': ['Clean Design', 'Simple Art', 'Modern Minimal'],
            'gothic': ['Gothic Style', 'Dark Art', 'Medieval'],
            'steampunk': ['Victorian', 'Industrial Art', 'Mechanical']
        }
        
        return style_map.get(style.lower(), [f"{style.title()} Art"])
    
    def _extract_theme_tags(self, enhanced_metadata: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Extract theme-based tags from metadata
        
        Args:
            enhanced_metadata: Enhanced metadata
            
        Returns:
            List of theme tag dictionaries
        """
        tags = []
        
        # Extract from categorized tags if available
        categorized_tags = enhanced_metadata.get('categorized_tags', {})
        
        # Subject tags
        subjects = categorized_tags.get('subjects', [])
        for subject in subjects[:3]:  # Limit to prevent tag spam
            tags.append({"name": subject.title()})
        
        # Setting tags
        settings = categorized_tags.get('settings', [])
        for setting in settings[:2]:
            tags.append({"name": f"{setting.title()} Scene"})
        
        # Object tags
        objects = categorized_tags.get('objects', [])
        for obj in objects[:3]:
            tags.append({"name": obj.title()})
        
        # Action tags
        actions = categorized_tags.get('actions', [])
        for action in actions[:2]:
            tags.append({"name": f"{action.title()} Art"})
        
        return tags
    
    def generate_user_tags(self, user_name: str, include_user_tag: bool = False) -> List[Dict[str, str]]:
        """
        Generate user-specific tags
        
        Args:
            user_name: Discord user name
            include_user_tag: Whether to include user name as tag
            
        Returns:
            List of user-related tag dictionaries
        """
        tags = []
        
        if include_user_tag:
            # Clean user name for tag (remove special characters)
            clean_user_name = ''.join(c for c in user_name if c.isalnum() or c in ' -_').strip()
            if clean_user_name:
                tags.append({"name": f"Created by {clean_user_name}"})
        
        # General creator tags
        tags.extend([
            {"name": "Discord Created"},
            {"name": "Community Art"},
            {"name": "User Generated"}
        ])
        
        return tags
    
    def validate_tags(self, tags: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Validate and clean tags
        
        Args:
            tags: List of tag dictionaries
            
        Returns:
            List of validated tag dictionaries
        """
        validated_tags = []
        
        for tag in tags:
            tag_name = tag.get("name", "").strip()
            
            # Skip empty tags
            if not tag_name:
                continue
            
            # Length validation (WooCommerce tag name limit)
            if len(tag_name) > 50:
                tag_name = tag_name[:47] + "..."
            
            # Clean tag name
            tag_name = self._clean_tag_name(tag_name)
            
            if tag_name:
                validated_tags.append({"name": tag_name})
        
        return validated_tags
    
    def _clean_tag_name(self, tag_name: str) -> str:
        """
        Clean tag name for WooCommerce compatibility
        
        Args:
            tag_name: Raw tag name
            
        Returns:
            Cleaned tag name
        """
        # Remove problematic characters
        cleaned = ''.join(c for c in tag_name if c.isalnum() or c in ' -_&().,')
        
        # Normalize whitespace
        cleaned = ' '.join(cleaned.split())
        
        # Capitalize properly
        cleaned = cleaned.title()
        
        return cleaned