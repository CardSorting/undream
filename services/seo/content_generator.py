"""
SEO Content Generator - Single Responsibility: AI-powered SEO content creation
Handles communication with Gemini AI for generating SEO-optimized product content
"""
import json
import logging
from typing import Dict, Any, Optional
import os
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class SEOContentGenerator:
    """
    Generates SEO-optimized content using Gemini 2.5 Pro
    Single Responsibility: AI content generation only
    """
    
    def __init__(self):
        """Initialize content generator with Gemini AI"""
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            self.client = genai.Client(api_key=api_key)
            self.available = True
            logger.info("SEO content generator initialized with Gemini 2.5 Pro")
        else:
            self.client = None
            self.available = False
            logger.warning("SEO content generator initialized without Gemini AI (no API key)")
    
    def generate_seo_content(self, product_type: str, original_prompt: str, 
                           context: str, keywords: Dict[str, Any]) -> Optional[str]:
        """
        Generate SEO content using Gemini 2.5 Pro
        
        Args:
            product_type: Type of product for optimization
            original_prompt: Original user prompt
            context: Additional context for generation
            keywords: Keyword strategy from analyzer
            
        Returns:
            JSON string with SEO content or None if generation fails
        """
        if not self.client:
            logger.warning("Cannot generate SEO content - no Gemini AI client available")
            return None
        
        try:
            # Build comprehensive prompt for Gemini
            seo_prompt = self._build_seo_prompt(product_type, original_prompt, context, keywords)
            
            logger.info(f"Generating SEO content with Gemini 2.5 Pro for {product_type}")
            
            # Generate content with Gemini 2.5 Pro
            response = self.client.models.generate_content(
                model="gemini-2.5-pro",
                contents=seo_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    system_instruction="You are an expert SEO copywriter specializing in e-commerce product optimization. Generate high-quality, SEO-optimized product content that converts visitors into customers while ranking well in search engines."
                )
            )
            
            if response and response.text:
                logger.info(f"Generated {len(response.text)} characters of SEO content with Gemini 2.5 Pro")
                return response.text
            else:
                logger.warning("Empty response from Gemini AI")
                return None
                
        except Exception as e:
            logger.error(f"Error generating SEO content with Gemini: {e}")
            return None
    
    def _build_seo_prompt(self, product_type: str, original_prompt: str, 
                         context: str, keywords: Dict[str, Any]) -> str:
        """Build comprehensive SEO prompt for Gemini AI"""
        
        # Extract top keywords for inclusion
        top_keywords = []
        for category in ['primary_keywords', 'commercial_keywords', 'long_tail_keywords']:
            if category in keywords:
                top_keywords.extend(keywords[category][:3])
        
        keyword_list = ', '.join(top_keywords[:10])
        
        prompt = f"""Create advanced SEO-optimized product content for a {product_type} following strict SEO requirements:

PRODUCT CONTEXT:
- Product Type: {product_type}
- Original Design Prompt: "{original_prompt}"
- Target Keywords: {keyword_list}
- Additional Context: {context}

CRITICAL SEO REQUIREMENTS (MUST FOLLOW):
1. FOCUS KEYWORD: Extract the primary focus keyword from the design prompt and use it:
   - At the beginning of the SEO title
   - In the meta description
   - At the beginning of content description
   - Throughout content with 1% keyword density (approximately 1 per 100 words)
   - In the URL slug

2. SEO TITLE REQUIREMENTS:
   - Start with focus keyword
   - Include at least one POWER WORD (Amazing, Ultimate, Premium, Professional, Exclusive, Stunning, Perfect, Best, Top, Quality)
   - Keep under 60 characters
   - Make it compelling and click-worthy

3. URL OPTIMIZATION:
   - Create short, keyword-rich URL slug (under 50 characters)
   - Use hyphens between words
   - Include focus keyword

4. CONTENT REQUIREMENTS:
   - Start content with focus keyword in first sentence
   - Maintain 1% keyword density throughout
   - Write 120-150 words total
   - Use natural language, avoid keyword stuffing

5. META DESCRIPTION:
   - Include focus keyword early
   - 150-160 characters
   - Compelling call-to-action

POWER WORDS TO USE:
Amazing, Ultimate, Premium, Professional, Exclusive, Stunning, Perfect, Best, Top, Quality, Masterpiece, Superior, Elite, Exceptional, Outstanding

TONE AND STYLE:
- Professional yet compelling
- Focus on benefits and quality
- Use emotional triggers
- Include commercial intent keywords

OUTPUT FORMAT (JSON):
{{
    "focus_keyword": "primary focus keyword extracted from prompt",
    "title": "Focus keyword + Power word + Product type (under 60 chars)",
    "short_description": "Focus keyword early + compelling call-to-action (150-160 chars)",
    "long_description": "HTML-formatted description starting with focus keyword, 120-150 words, 1% keyword density",
    "meta_keywords": ["focus_keyword", "commercial_keywords", "long_tail_keywords"],
    "product_tags": [{{"name": "Tag Name"}}, {{"name": "Another Tag"}}],
    "alt_text": "Descriptive alt text including focus keyword",
    "seo_slug": "focus-keyword-product-type (under 50 chars)",
    "keyword_density": "1.0",
    "power_words_used": ["list", "of", "power", "words", "included"],
    "url_length": 45
}}

Generate optimized content that converts visitors into customers while ranking well in search engines."""
        
        return prompt
    
    def _generate_template_content(self, product_type: str, original_prompt: str, 
                                 keywords: Dict[str, Any]) -> Dict[str, Any]:
        """Generate SEO content using template-based approach"""
        
        # Extract key theme from prompt
        theme = self._extract_theme(original_prompt)
        
        # Get top keywords
        top_keywords = []
        for category in ['primary_keywords', 'commercial_keywords', 'long_tail_keywords']:
            if category in keywords:
                top_keywords.extend(keywords[category][:3])
        
        # Generate optimized content
        title = f"Custom {product_type.replace('_', ' ').title()} - {theme}"
        if len(title) > 70:
            title = f"Custom {product_type.replace('_', ' ').title()}"
        
        short_description = f"Premium {product_type.replace('_', ' ')} featuring {theme.lower()}. High-quality materials and professional craftsmanship."
        if len(short_description) > 160:
            short_description = f"High-quality custom {product_type.replace('_', ' ')} with premium materials and professional design."
        
        long_description = f"""<h3>Premium Custom {product_type.replace('_', ' ').title()}</h3>
<p>Experience exceptional quality with our custom {product_type.replace('_', ' ')} featuring {theme.lower()}. 
Crafted with premium materials and attention to detail for lasting durability and satisfaction.</p>
<ul>
<li>High-quality materials and construction</li>
<li>Professional-grade printing and finishing</li>
<li>Unique custom design based on your vision</li>
<li>Made to order with careful quality control</li>
</ul>"""
        
        # Generate product tags
        product_tags = [
            {"name": f"Custom {product_type.replace('_', ' ').title()}"},
            {"name": "High Quality"},
            {"name": "Made to Order"}
        ]
        
        # Add theme-based tags
        theme_words = theme.split()
        for word in theme_words[:2]:
            if len(word) > 3:
                product_tags.append({"name": word.title()})
        
        return {
            "title": title,
            "short_description": short_description,
            "long_description": long_description,
            "meta_keywords": top_keywords[:10] if top_keywords else [f"custom {product_type}", "high quality"],
            "product_tags": product_tags[:6],
            "alt_text": f"Custom {product_type.replace('_', ' ')} featuring {theme.lower()}",
            "seo_slug": f"custom-{product_type.replace('_', '-')}-{theme.lower().replace(' ', '-')}"[:50]
        }
    
    def _extract_theme(self, prompt: str) -> str:
        """Extract main theme from user prompt"""
        # Simple theme extraction
        words = [word.strip(".,!?") for word in prompt.split() if len(word) > 3]
        if words:
            if len(words) == 1:
                return f"{words[0]} themed"
            else:
                return f"{' '.join(words[:2])} design"
        return "unique artistic"
    
    def validate_ai_availability(self) -> bool:
        """Check if AI content generation is available"""
        return self.available
    
    def get_generation_status(self) -> Dict[str, Any]:
        """Get status information about content generation capabilities"""
        return {
            "gemini_available": self.client is not None,
            "api_key_configured": bool(os.environ.get("GEMINI_API_KEY")),
            "model_name": "gemini-2.5-pro" if self.client else None,
            "available": self.available
        }