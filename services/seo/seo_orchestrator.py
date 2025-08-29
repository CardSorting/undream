"""
SEO Orchestrator - Single Responsibility: Coordinate all SEO services
Orchestrates keyword analysis, content generation, JSON parsing, and fallback handling
"""
import logging
from typing import Dict, Any, Optional

from .keyword_analyzer import SEOKeywordAnalyzer
from .content_generator import SEOContentGenerator
from .json_parser import SEOJSONParser
from .fallback_provider import SEOFallbackProvider

logger = logging.getLogger(__name__)

class SEOOrchestrator:
    """
    Orchestrates all SEO services with separation of concerns
    Single Responsibility: Service coordination and workflow management
    """
    
    def __init__(self):
        """Initialize orchestrator with all SEO services"""
        self.keyword_analyzer = SEOKeywordAnalyzer()
        self.content_generator = SEOContentGenerator()
        self.json_parser = SEOJSONParser()
        self.fallback_provider = SEOFallbackProvider()
        
        logger.info("SEO orchestrator initialized with separated services")
    
    def optimize_product_seo(self, product_type: str, original_prompt: str, 
                           enhanced_metadata: Optional[Dict[str, Any]] = None,
                           user_name: str = "") -> Dict[str, Any]:
        """
        Complete SEO optimization workflow using separated services
        
        Args:
            product_type: Type of product for optimization
            original_prompt: Original user prompt
            enhanced_metadata: Enhanced metadata for context
            user_name: Username for personalization
            
        Returns:
            Complete SEO-optimized content dictionary
        """
        try:
            logger.info(f"Starting SEO optimization for {product_type}")
            
            # Step 1: Analyze keywords
            keyword_strategy = self.keyword_analyzer.analyze_keywords(
                product_type, original_prompt, enhanced_metadata
            )
            
            # Step 2: Generate context for AI
            context = self._build_optimization_context(product_type, enhanced_metadata)
            
            # Step 3: Generate SEO content with AI
            ai_response = self.content_generator.generate_seo_content(
                product_type, original_prompt, context, keyword_strategy
            )
            
            # Step 4: Parse AI response
            if ai_response:
                parsed_content = self.json_parser.parse_seo_response(ai_response)
                
                if parsed_content and self.json_parser.validate_seo_structure(parsed_content):
                    # Step 5: Sanitize and return AI-generated content
                    sanitized_content = self.json_parser.sanitize_seo_content(parsed_content)
                    logger.info(f"Successfully generated AI SEO content for {product_type}")
                    return sanitized_content
                else:
                    logger.warning("AI content validation failed, using fallback")
            else:
                logger.warning("No AI response received, using fallback")
            
            # Step 6: Use fallback if AI fails
            fallback_content = self.fallback_provider.generate_fallback_content(
                product_type, original_prompt, user_name
            )
            
            logger.info(f"Using fallback SEO content for {product_type}")
            return fallback_content
            
        except Exception as e:
            logger.error(f"SEO optimization failed: {e}")
            # Emergency fallback
            return self.fallback_provider.get_emergency_content(product_type)
    
    def _build_optimization_context(self, product_type: str, 
                                   enhanced_metadata: Optional[Dict[str, Any]]) -> str:
        """Build context for SEO optimization"""
        context_parts = []
        
        # Product type context
        product_contexts = {
            "playmat": "Gaming playmats are essential accessories for tabletop gamers, providing a smooth surface for card games and protecting valuable cards. Target audience includes TCG players, board gamers, and tabletop enthusiasts.",
            "atc": "Artist Trading Cards are collectible miniature artworks traded among artists and collectors. Popular in art communities, scrapbooking, and mixed media art. Standard size is 2.5x3.5 inches.",
            "shirt": "Custom t-shirts are popular apparel items for personal expression, gifts, and brand promotion. Made from comfortable cotton blends with high-quality printing.",
            "hoodie": "Custom hoodies provide warmth and style, popular for casual wear, team merchandise, and personal expression. Features include adjustable hoods and kangaroo pockets."
        }
        
        if product_type in product_contexts:
            context_parts.append(f"Product Context: {product_contexts[product_type]}")
        
        # Metadata context
        if enhanced_metadata:
            if enhanced_metadata.get('detected_style'):
                context_parts.append(f"Art Style: {enhanced_metadata['detected_style']}")
            
            if enhanced_metadata.get('dominant_colors'):
                colors = ', '.join(enhanced_metadata['dominant_colors'][:3])
                context_parts.append(f"Color Palette: {colors}")
            
            if enhanced_metadata.get('detected_mood'):
                context_parts.append(f"Mood/Atmosphere: {enhanced_metadata['detected_mood']}")
        
        return "\n".join(context_parts)
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get status of all SEO services"""
        return {
            "keyword_analyzer": "available",
            "content_generator": self.content_generator.get_generation_status(),
            "json_parser": "available",
            "fallback_provider": "available",
            "orchestrator": "operational"
        }
    
    def validate_services(self) -> bool:
        """Validate all services are operational"""
        try:
            # Test keyword analyzer
            test_keywords = self.keyword_analyzer.analyze_keywords("playmat", "test prompt")
            if not test_keywords:
                return False
            
            # Test JSON parser
            test_json = '{"title": "test", "short_description": "test"}'
            parsed = self.json_parser.parse_seo_response(test_json)
            if not parsed:
                return False
            
            # Test fallback provider
            fallback = self.fallback_provider.generate_fallback_content("playmat", "test")
            if not fallback:
                return False
            
            logger.info("All SEO services validated successfully")
            return True
            
        except Exception as e:
            logger.error(f"Service validation failed: {e}")
            return False