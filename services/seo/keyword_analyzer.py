"""
SEO Keyword Analyzer - Single Responsibility: Keyword research and analysis
Handles keyword extraction, LSI analysis, and search optimization strategies
"""
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class SEOKeywordAnalyzer:
    """
    Analyzes and generates SEO keywords based on product context
    Single Responsibility: Keyword research and optimization strategy
    """
    
    def __init__(self):
        """Initialize keyword analyzer with industry-specific keyword databases"""
        self.product_keywords = {
            "playmat": {
                "primary": ["gaming playmat", "custom playmat", "tabletop gaming"],
                "long_tail": ["premium gaming playmat", "non-slip playmat", "stitched edge playmat"],
                "commercial": ["buy gaming playmat", "best playmat", "professional playmat"],
                "local": ["gaming store", "tabletop shop", "game accessories"]
            },
            "atc": {
                "primary": ["artist trading card", "ATC", "collectible card"],
                "long_tail": ["miniature art card", "trading card art", "collectible artist card"],
                "commercial": ["buy artist card", "unique trading card", "custom ATC"],
                "local": ["art collector", "trading card shop", "artist community"]
            },
            "shirt": {
                "primary": ["custom t-shirt", "printed shirt", "graphic tee"],
                "long_tail": ["unique design shirt", "artistic t-shirt", "custom apparel"],
                "commercial": ["buy custom shirt", "personalized tee", "quality shirt"],
                "local": ["custom printing", "apparel store", "t-shirt shop"]
            }
        }
        
        self.semantic_keywords = {
            "quality": ["premium", "high-quality", "professional", "durable", "superior"],
            "customization": ["custom", "personalized", "unique", "bespoke", "tailored"],
            "art": ["artistic", "creative", "design", "artwork", "visual"],
            "gaming": ["tabletop", "board game", "card game", "RPG", "gaming"]
        }
    
    def analyze_keywords(self, product_type: str, prompt: str, enhanced_metadata: Optional[Dict[str, Any]] = None) -> Dict[str, List[str]]:
        """
        Analyze and generate comprehensive keyword strategy
        
        Args:
            product_type: Type of product for context
            prompt: Original user prompt for content analysis
            enhanced_metadata: Enhanced metadata for additional context
            
        Returns:
            Dictionary with categorized keyword lists
        """
        try:
            # Extract base keywords for product type
            base_keywords = self.product_keywords.get(product_type, self.product_keywords["playmat"])
            
            # Analyze prompt for content-specific keywords
            content_keywords = self._extract_content_keywords(prompt)
            
            # Generate LSI keywords
            lsi_keywords = self._generate_lsi_keywords(content_keywords, product_type)
            
            # Analyze metadata for additional context
            metadata_keywords = self._extract_metadata_keywords(enhanced_metadata) if enhanced_metadata else []
            
            # Combine and categorize all keywords
            keyword_strategy = {
                "primary_keywords": base_keywords["primary"] + content_keywords[:3],
                "long_tail_keywords": base_keywords["long_tail"] + lsi_keywords,
                "commercial_keywords": base_keywords["commercial"],
                "local_keywords": base_keywords["local"],
                "semantic_keywords": self._get_semantic_keywords(prompt, product_type),
                "metadata_keywords": metadata_keywords,
                "buyer_intent_keywords": self._generate_buyer_intent_keywords(product_type),
                "voice_search_keywords": self._generate_voice_search_keywords(product_type, prompt)
            }
            
            logger.info(f"Generated keyword strategy for {product_type}: {sum(len(v) for v in keyword_strategy.values())} total keywords")
            return keyword_strategy
            
        except Exception as e:
            logger.error(f"Error analyzing keywords: {e}")
            return self._get_fallback_keywords(product_type)
    
    def _extract_content_keywords(self, prompt: str) -> List[str]:
        """Extract relevant keywords from user prompt"""
        # Common keywords that translate well to SEO
        prompt_lower = prompt.lower()
        extracted = []
        
        # Extract color keywords
        colors = ["red", "blue", "green", "yellow", "purple", "black", "white", "gold", "silver"]
        for color in colors:
            if color in prompt_lower:
                extracted.append(f"{color} design")
        
        # Extract style keywords
        styles = ["fantasy", "sci-fi", "nature", "abstract", "vintage", "modern", "artistic"]
        for style in styles:
            if style in prompt_lower or any(word in prompt_lower for word in [style.replace("-", " ")]):
                extracted.append(f"{style} art")
        
        # Extract subject keywords (first 3 meaningful words)
        words = [word.strip(".,!?") for word in prompt.split() if len(word) > 3]
        extracted.extend(words[:3])
        
        return list(set(extracted))[:8]  # Limit and deduplicate
    
    def _generate_lsi_keywords(self, content_keywords: List[str], product_type: str) -> List[str]:
        """Generate Latent Semantic Indexing keywords"""
        lsi_keywords = []
        
        # Product-specific LSI expansion
        lsi_patterns = {
            "playmat": ["mat", "surface", "gaming gear", "table protection"],
            "atc": ["card", "collectible", "miniature", "art piece"],
            "shirt": ["apparel", "clothing", "wearable", "fashion"]
        }
        
        base_terms = lsi_patterns.get(product_type, [])
        
        # Combine content keywords with LSI terms
        for keyword in content_keywords[:3]:
            for term in base_terms:
                lsi_keywords.append(f"{keyword} {term}")
        
        return lsi_keywords[:6]
    
    def _extract_metadata_keywords(self, enhanced_metadata: Dict[str, Any]) -> List[str]:
        """Extract SEO keywords from enhanced metadata"""
        keywords = []
        
        if enhanced_metadata.get('detected_style'):
            style = enhanced_metadata['detected_style']
            keywords.extend([f"{style} design", f"{style} art"])
        
        if enhanced_metadata.get('dominant_colors'):
            for color in enhanced_metadata['dominant_colors'][:2]:
                keywords.append(f"{color} artwork")
        
        if enhanced_metadata.get('detected_mood'):
            mood = enhanced_metadata['detected_mood']
            keywords.append(f"{mood} design")
        
        return keywords[:5]
    
    def _get_semantic_keywords(self, prompt: str, product_type: str) -> List[str]:
        """Get semantic keywords based on content analysis"""
        semantic_matches = []
        prompt_lower = prompt.lower()
        
        for category, keywords in self.semantic_keywords.items():
            for keyword in keywords:
                if keyword in prompt_lower:
                    semantic_matches.append(f"{keyword} {product_type}")
                    break
        
        return semantic_matches[:4]
    
    def _generate_buyer_intent_keywords(self, product_type: str) -> List[str]:
        """Generate keywords targeting buyer intent"""
        intent_keywords = [
            f"buy {product_type}",
            f"purchase {product_type}",
            f"order custom {product_type}",
            f"best {product_type}",
            f"{product_type} for sale",
            f"quality {product_type}"
        ]
        return intent_keywords[:4]
    
    def _generate_voice_search_keywords(self, product_type: str, prompt: str) -> List[str]:
        """Generate keywords optimized for voice search"""
        voice_keywords = [
            f"where to buy {product_type}",
            f"what is the best {product_type}",
            f"how to choose {product_type}",
            f"custom {product_type} near me"
        ]
        
        # Add prompt-specific voice search terms
        if len(prompt.split()) > 2:
            voice_keywords.append(f"find {prompt[:30]} {product_type}")
        
        return voice_keywords[:3]
    
    def _get_fallback_keywords(self, product_type: str) -> Dict[str, List[str]]:
        """Fallback keyword strategy when analysis fails"""
        base = self.product_keywords.get(product_type, self.product_keywords["playmat"])
        
        return {
            "primary_keywords": base["primary"],
            "long_tail_keywords": base["long_tail"],
            "commercial_keywords": base["commercial"],
            "local_keywords": base["local"],
            "semantic_keywords": ["custom art", "unique design"],
            "metadata_keywords": [],
            "buyer_intent_keywords": [f"buy {product_type}", f"best {product_type}"],
            "voice_search_keywords": [f"where to buy {product_type}"]
        }
    
    def get_top_keywords(self, keyword_strategy: Dict[str, List[str]], limit: int = 15) -> List[str]:
        """
        Get top performing keywords from strategy
        
        Args:
            keyword_strategy: Full keyword strategy from analyze_keywords
            limit: Maximum number of keywords to return
            
        Returns:
            List of top keywords prioritized by commercial value
        """
        # Priority order: commercial > primary > long_tail > others
        priority_order = [
            "commercial_keywords",
            "primary_keywords", 
            "buyer_intent_keywords",
            "long_tail_keywords",
            "semantic_keywords",
            "voice_search_keywords",
            "metadata_keywords",
            "local_keywords"
        ]
        
        top_keywords = []
        for category in priority_order:
            if category in keyword_strategy:
                remaining_slots = limit - len(top_keywords)
                if remaining_slots <= 0:
                    break
                top_keywords.extend(keyword_strategy[category][:remaining_slots])
        
        return list(set(top_keywords))[:limit]  # Deduplicate and limit