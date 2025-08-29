"""
Metadata enhancer for generated images with comprehensive alt text and metadata generation
"""
import logging
import re
from typing import Dict, Optional, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class ImageMetadataEnhancer:
    """Enhanced metadata and alt text generation for AI-generated images"""
    
    def __init__(self):
        """Initialize metadata enhancer with art style detection and keyword extraction"""
        self.art_styles = {
            'fantasy': ['dragon', 'wizard', 'magic', 'medieval', 'knight', 'castle', 'elf', 'dwarf', 'orc'],
            'sci-fi': ['robot', 'space', 'alien', 'futuristic', 'cyberpunk', 'starship', 'laser', 'android'],
            'nature': ['forest', 'mountain', 'ocean', 'tree', 'flower', 'landscape', 'sunset', 'wildlife'],
            'abstract': ['geometric', 'pattern', 'color', 'shape', 'minimalist', 'modern', 'contemporary'],
            'portrait': ['person', 'face', 'character', 'human', 'portrait', 'expression', 'emotion'],
            'animal': ['cat', 'dog', 'bird', 'wolf', 'tiger', 'lion', 'bear', 'horse', 'eagle'],
            'urban': ['city', 'building', 'street', 'skyscraper', 'urban', 'architecture', 'modern'],
            'vintage': ['retro', 'classic', 'vintage', 'antique', 'old-fashioned', 'nostalgic'],
            'dark': ['gothic', 'dark', 'shadow', 'mysterious', 'horror', 'spooky', 'noir'],
            'colorful': ['vibrant', 'bright', 'rainbow', 'neon', 'colorful', 'vivid', 'bold']
        }
        
        self.color_terms = [
            'red', 'blue', 'green', 'yellow', 'purple', 'orange', 'pink', 'black', 'white',
            'gold', 'silver', 'crimson', 'azure', 'emerald', 'violet', 'amber', 'indigo',
            'turquoise', 'magenta', 'bronze', 'platinum', 'copper', 'sapphire', 'ruby'
        ]
        
        self.mood_keywords = {
            'peaceful': ['calm', 'serene', 'peaceful', 'tranquil', 'gentle', 'soft'],
            'dramatic': ['dramatic', 'intense', 'powerful', 'bold', 'striking', 'dynamic'],
            'mysterious': ['mysterious', 'enigmatic', 'hidden', 'secret', 'shadowy'],
            'joyful': ['happy', 'joyful', 'cheerful', 'bright', 'uplifting', 'positive'],
            'ethereal': ['ethereal', 'dreamy', 'magical', 'otherworldly', 'celestial'],
            'epic': ['epic', 'heroic', 'legendary', 'grand', 'monumental', 'majestic']
        }
    
    def generate_enhanced_alt_text(self, prompt: str, product_type: str = "playmat", 
                                 aspect_ratio: str = "16:9", user_name: str = None) -> str:
        """
        Generate comprehensive, SEO-friendly alt text for the image
        
        Args:
            prompt: Original user prompt
            product_type: Type of product (playmat, atc)
            aspect_ratio: Image aspect ratio
            user_name: Creator's name
            
        Returns:
            Enhanced alt text optimized for accessibility and SEO
        """
        try:
            # Extract key elements from prompt
            art_style = self._detect_art_style(prompt)
            colors = self._extract_colors(prompt)
            mood = self._detect_mood(prompt)
            subjects = self._extract_subjects(prompt)
            
            # Build descriptive alt text components
            components = []
            
            # Product type description
            if product_type == "atc":
                components.append("Custom Artist Trading Card featuring")
            else:
                components.append("Custom gaming playmat design featuring")
            
            # Main subject/content
            if subjects:
                components.append(f"a {subjects[0]}")
                if len(subjects) > 1:
                    components.append(f"with {', '.join(subjects[1:3])}")
            else:
                # Use first 30 characters of cleaned prompt if no subjects detected
                clean_prompt = self._clean_prompt_text(prompt)
                components.append(f"artwork inspired by '{clean_prompt[:30]}{'...' if len(clean_prompt) > 30 else ''}'")
            
            # Art style
            if art_style:
                components.append(f"in {art_style} style")
            
            # Color palette
            if colors:
                if len(colors) == 1:
                    components.append(f"with {colors[0]} tones")
                else:
                    components.append(f"featuring {' and '.join(colors[:2])} colors")
            
            # Mood/atmosphere
            if mood:
                components.append(f"creating a {mood} atmosphere")
            
            # Technical details
            if aspect_ratio == "9:16":
                components.append("optimized for portrait format")
            else:
                components.append("optimized for landscape format")
            
            # Creator attribution
            if user_name:
                components.append(f"created by {user_name}")
            
            # Combine components into natural alt text
            alt_text = " ".join(components)
            
            # Ensure proper capitalization and length limits
            alt_text = alt_text[0].upper() + alt_text[1:] if alt_text else ""
            
            # Limit to 125 characters for optimal SEO
            if len(alt_text) > 125:
                alt_text = alt_text[:122] + "..."
            
            logger.info(f"Generated enhanced alt text: {alt_text}")
            return alt_text
            
        except Exception as e:
            logger.error(f"Error generating enhanced alt text: {e}")
            # Fallback to basic alt text
            return f"Custom {product_type} artwork: {prompt[:50]}{'...' if len(prompt) > 50 else ''}"
    
    def generate_image_metadata(self, prompt: str, user_name: str, product_type: str = "playmat",
                              aspect_ratio: str = "16:9", revised_prompt: str = None) -> Dict[str, Any]:
        """
        Generate comprehensive metadata for the image
        
        Args:
            prompt: Original user prompt
            user_name: Creator's name
            product_type: Type of product
            aspect_ratio: Image aspect ratio
            revised_prompt: AI-revised prompt if available
            
        Returns:
            Dictionary containing comprehensive metadata (never None)
        """
        # Validate inputs first
        if not prompt or not isinstance(prompt, str):
            prompt = "custom artwork"
        if not user_name or not isinstance(user_name, str):
            user_name = "Anonymous"
        if not product_type or not isinstance(product_type, str):
            product_type = "playmat"
        if not aspect_ratio or not isinstance(aspect_ratio, str):
            aspect_ratio = "16:9"
            
        try:
            logger.info(f"Starting metadata generation for prompt: '{prompt[:50]}...', user: '{user_name}', type: '{product_type}'")
            
            # Extract analytical data with error checking
            art_style = self._detect_art_style(prompt)
            logger.debug(f"Detected art style: {art_style}")
            
            colors = self._extract_colors(prompt)
            logger.debug(f"Extracted colors: {colors}")
            
            mood = self._detect_mood(prompt)
            logger.debug(f"Detected mood: {mood}")
            
            subjects = self._extract_subjects(prompt)
            logger.debug(f"Extracted subjects: {subjects}")
            
            keywords = self._extract_keywords(prompt)
            logger.debug(f"Extracted keywords: {len(keywords)} items")
            
            # Generate image title with error checking
            title = self._generate_image_title(prompt, product_type, art_style)
            if not title:
                title = f"Custom {product_type.title()} Artwork"
                logger.warning(f"Title generation failed, using fallback: {title}")
            logger.debug(f"Generated title: {title}")
            
            # Generate description with error checking
            description = self._generate_image_description(prompt, subjects, art_style, mood, colors)
            if not description:
                description = f"Custom artwork based on: {prompt}"
                logger.warning(f"Description generation failed, using fallback: {description}")
            logger.debug(f"Generated description: {description[:100]}...")
            
            # Generate SEO keywords with error checking
            seo_keywords = self._generate_seo_keywords(prompt, art_style, colors, mood, subjects, product_type)
            if not seo_keywords:
                seo_keywords = [f"{product_type} artwork", "custom design"]
                logger.warning(f"SEO keywords generation failed, using fallback: {seo_keywords}")
            logger.debug(f"Generated SEO keywords: {len(seo_keywords)} items")
            
            metadata = {
                # Core identification
                'title': title,
                'description': description,
                'alt_text': self.generate_enhanced_alt_text(prompt, product_type, aspect_ratio, user_name),
                
                # Creator information
                'creator': user_name,
                'creation_date': datetime.now().isoformat(),
                
                # Content analysis
                'detected_style': art_style,
                'detected_colors': colors,
                'detected_mood': mood,
                'detected_subjects': subjects,
                'keywords': keywords,
                
                # Technical specifications
                'product_type': product_type,
                'aspect_ratio': aspect_ratio,
                'format': 'AI-generated digital artwork',
                
                # Prompts
                'original_prompt': prompt,
                'revised_prompt': revised_prompt or prompt,
                
                # SEO optimization
                'seo_keywords': seo_keywords,
                'category_tags': self._generate_category_tags(art_style, subjects, product_type),
                
                # WordPress/WooCommerce specific
                'image_class': f"{product_type}-artwork",
                'accessibility_note': f"Accessible {product_type} design with descriptive alt text",
                
                # Additional metadata for advanced features
                'complexity_score': self._calculate_complexity_score(prompt),
                'commercial_use': True,
                'license': 'Custom artwork for personal/commercial use'
            }
            
            logger.info(f"Generated comprehensive metadata for {product_type}: {len(metadata)} fields")
            return metadata
            
        except Exception as e:
            logger.error(f"Error generating image metadata: {e}")
            # Always return a valid dictionary, never None
            fallback_metadata = {
                'title': f"Custom {product_type.title()}",
                'description': prompt,
                'alt_text': f"Custom {product_type} artwork",
                'creator': user_name,
                'creation_date': datetime.now().isoformat(),
                'product_type': product_type,
                'aspect_ratio': aspect_ratio,
                'detected_style': None,
                'detected_colors': [],
                'detected_mood': None,
                'detected_subjects': [],
                'keywords': [],
                'seo_keywords': [],
                'category_tags': [],
                'original_prompt': prompt,
                'revised_prompt': prompt,
                'format': 'AI-generated digital artwork',
                'commercial_use': True,
                'license': 'Custom artwork for personal/commercial use'
            }
            logger.info(f"Using fallback metadata for {product_type}")
            return fallback_metadata
    
    def _detect_art_style(self, prompt: str) -> Optional[str]:
        """Detect the primary art style from the prompt"""
        prompt_lower = prompt.lower()
        style_scores = {}
        
        for style, keywords in self.art_styles.items():
            score = sum(1 for keyword in keywords if keyword in prompt_lower)
            if score > 0:
                style_scores[style] = score
        
        if style_scores:
            best_style = max(style_scores, key=style_scores.get)
            return best_style
        return None
    
    def _extract_colors(self, prompt: str) -> List[str]:
        """Extract color terms from the prompt"""
        prompt_lower = prompt.lower()
        found_colors = []
        
        for color in self.color_terms:
            if color in prompt_lower:
                found_colors.append(color)
        
        return found_colors[:3]  # Limit to top 3 colors
    
    def _detect_mood(self, prompt: str) -> Optional[str]:
        """Detect the emotional mood from the prompt"""
        prompt_lower = prompt.lower()
        mood_scores = {}
        
        for mood, keywords in self.mood_keywords.items():
            score = sum(1 for keyword in keywords if keyword in prompt_lower)
            if score > 0:
                mood_scores[mood] = score
        
        if mood_scores:
            best_mood = max(mood_scores, key=mood_scores.get)
            return best_mood
        return None
    
    def _extract_subjects(self, prompt: str) -> List[str]:
        """Extract main subjects/objects from the prompt"""
        # Common subjects that appear in art prompts
        subject_patterns = [
            r'\b(dragon|wizard|knight|warrior|mage|sorceress|king|queen)\b',
            r'\b(castle|tower|forest|mountain|ocean|city|village)\b',
            r'\b(sword|staff|shield|crown|armor|weapon)\b',
            r'\b(fire|water|lightning|ice|earth|wind|magic)\b',
            r'\b(creature|beast|monster|demon|angel|spirit)\b'
        ]
        
        subjects = []
        prompt_lower = prompt.lower()
        
        for pattern in subject_patterns:
            matches = re.findall(pattern, prompt_lower)
            subjects.extend(matches)
        
        return list(set(subjects))[:5]  # Remove duplicates and limit
    
    def _extract_keywords(self, prompt: str) -> List[str]:
        """Extract relevant keywords for categorization"""
        # Split prompt into words and filter meaningful terms
        words = re.findall(r'\b[a-zA-Z]{3,}\b', prompt.lower())
        
        # Filter out common stop words
        stop_words = {'the', 'and', 'with', 'featuring', 'showing', 'art', 'artwork', 'image', 'picture'}
        keywords = [word for word in words if word not in stop_words]
        
        # Limit to most relevant keywords
        return keywords[:10]
    
    def _generate_image_title(self, prompt: str, product_type: str, art_style: Optional[str] = None) -> str:
        """Generate SEO-optimized title for the image"""
        # Extract first meaningful phrase from prompt
        words = prompt.split()[:6]  # Take first 6 words
        title_base = ' '.join(words)
        
        if len(title_base) > 40:
            title_base = title_base[:37] + "..."
        
        if art_style:
            if product_type == "atc":
                return f"{title_base} - {art_style.title()} Artist Trading Card"
            else:
                return f"{title_base} - {art_style.title()} Gaming Playmat"
        else:
            if product_type == "atc":
                return f"{title_base} - Custom Artist Trading Card"
            else:
                return f"{title_base} - Custom Gaming Playmat"
    
    def _generate_image_description(self, prompt: str, subjects: List[str], 
                                  art_style: Optional[str] = None, mood: Optional[str] = None, colors: Optional[List[str]] = None) -> str:
        """Generate detailed description for the image"""
        description_parts = []
        
        # Start with core prompt
        description_parts.append(f"Original concept: {prompt}")
        
        # Add detected elements
        if art_style:
            description_parts.append(f"Art style: {art_style.title()}")
        
        if subjects:
            description_parts.append(f"Main elements: {', '.join(subjects[:3])}")
        
        if mood:
            description_parts.append(f"Atmosphere: {mood}")
        
        if colors:
            description_parts.append(f"Color palette: {', '.join(colors)}")
        
        return ". ".join(description_parts) + "."
    
    def _generate_seo_keywords(self, prompt: str, art_style: Optional[str] = None, colors: Optional[List[str]] = None,
                             mood: Optional[str] = None, subjects: Optional[List[str]] = None, product_type: str = "playmat") -> List[str]:
        """Generate SEO-optimized keywords"""
        keywords = []
        
        # Product type keywords
        if product_type == "atc":
            keywords.extend(["artist trading card", "ATC", "collectible card", "miniature art", "trading card art"])
        else:
            keywords.extend(["gaming playmat", "custom playmat", "tabletop gaming", "card game mat", "game accessory"])
        
        # Style keywords
        if art_style:
            keywords.append(f"{art_style} art")
            keywords.append(f"{art_style} design")
        
        # Subject keywords
        if subjects:
            keywords.extend(subjects[:3])
        
        # Color keywords
        if colors:
            keywords.extend([f"{color} artwork" for color in colors[:2]])
        
        # Mood keywords
        if mood:
            keywords.append(f"{mood} art")
        
        # Generic valuable keywords
        keywords.extend([
            "custom artwork", "digital art", "AI generated", "unique design", 
            "gaming accessory", "collectible art", "personalized gift"
        ])
        
        return list(set(keywords))[:15]  # Remove duplicates and limit
    
    def _generate_category_tags(self, art_style: Optional[str] = None, subjects: Optional[List[str]] = None, 
                              product_type: str = "playmat") -> List[str]:
        """Generate category tags for organization"""
        tags = []
        
        # Base product tags
        if product_type == "atc":
            tags.extend(["Artist Trading Cards", "Collectibles", "Miniature Art"])
        else:
            tags.extend(["Gaming Playmats", "Game Accessories", "Tabletop Gaming"])
        
        # Style-based tags
        if art_style:
            style_map = {
                'fantasy': ["Fantasy Art", "Medieval", "Magic"],
                'sci-fi': ["Science Fiction", "Futuristic", "Space"],
                'nature': ["Nature Art", "Landscapes", "Wildlife"],
                'abstract': ["Abstract Art", "Modern Design", "Geometric"],
                'portrait': ["Character Art", "Portraits", "People"],
                'animal': ["Animal Art", "Wildlife", "Creatures"],
                'urban': ["Urban Art", "Architecture", "City"],
                'vintage': ["Vintage Style", "Retro", "Classic"],
                'dark': ["Gothic Art", "Dark Fantasy", "Horror"],
                'colorful': ["Vibrant Art", "Colorful Design", "Bold"]
            }
            if art_style in style_map:
                tags.extend(style_map[art_style])
        
        # Subject-based tags
        if subjects:
            tags.extend([subject.title() for subject in subjects[:3]])
        
        return list(set(tags))[:8]  # Remove duplicates and limit
    
    def _calculate_complexity_score(self, prompt: str) -> float:
        """Calculate a complexity score based on prompt detail"""
        # Simple heuristic based on prompt length and detail words
        detail_words = ['detailed', 'intricate', 'complex', 'elaborate', 'ornate', 'magnificent']
        
        base_score = min(len(prompt.split()) / 20.0, 1.0)  # Length component
        detail_score = sum(0.2 for word in detail_words if word.lower() in prompt.lower())
        
        return min(base_score + detail_score, 1.0)
    
    def _clean_prompt_text(self, prompt: str) -> str:
        """Clean prompt text for use in descriptions"""
        # Remove extra whitespace and normalize
        cleaned = re.sub(r'\s+', ' ', prompt.strip())
        return cleaned