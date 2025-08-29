"""
SEO Optimization Service - Uses Separated Architecture
Provides SEO optimization using the new SOLID-compliant separated services
"""
import logging
from typing import Dict, Any, Optional

from services.seo.seo_orchestrator import SEOOrchestrator

logger = logging.getLogger(__name__)

class SEOOptimizationService:
    """
    Backward compatible SEO service using separated architecture
    Maintains the same interface while leveraging the new SOLID-compliant services
    """
    
    def __init__(self, gemini_api_key: Optional[str] = None):
        """Initialize SEO service with separated architecture"""
        self.orchestrator = SEOOrchestrator()
        logger.info("SEO optimization service V2 initialized with separated architecture")
    
    def optimize_product_seo(self, 
                            product_type: str,
                            original_prompt: str,
                            enhanced_metadata: Optional[Dict[str, Any]] = None,
                            price: str = "0.00") -> Dict[str, Any]:
        """
        Generate comprehensive SEO-optimized content for a product
        
        Args:
            product_type: Type of product (playmat, shirt, mug, etc.)
            original_prompt: Original image generation prompt
            enhanced_metadata: Enhanced metadata from image analysis
            price: Product price for SEO context
            
        Returns:
            Dictionary with SEO-optimized title, description, tags, and keywords
        """
        try:
            logger.info(f"Optimizing SEO for {product_type} using separated architecture")
            
            # Use the orchestrator to generate SEO content
            seo_content = self.orchestrator.optimize_product_seo(
                product_type=product_type,
                original_prompt=original_prompt,
                enhanced_metadata=enhanced_metadata,
                user_name=""  # Can be enhanced later if needed
            )
            
            # Ensure backward compatibility by maintaining expected structure
            return self._ensure_backward_compatibility(seo_content)
            
        except Exception as e:
            logger.error(f"SEO optimization failed: {e}")
            # Use emergency fallback
            return self.orchestrator.fallback_provider.get_emergency_content(product_type)
    
    def _ensure_backward_compatibility(self, seo_content: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure the returned content maintains backward compatibility"""
        
        # Ensure all expected fields are present
        compatible_content = {
            "title": seo_content.get("title", "Custom Product"),
            "short_description": seo_content.get("short_description", "High-quality custom product"),
            "long_description": seo_content.get("long_description", "<p>Premium custom product</p>"),
            "meta_keywords": seo_content.get("meta_keywords", []),
            "product_tags": seo_content.get("product_tags", []),
            "alt_text": seo_content.get("alt_text", "Custom product design"),
            "seo_slug": seo_content.get("seo_slug", "custom-product")
        }
        
        # Ensure proper data types
        if not isinstance(compatible_content["meta_keywords"], list):
            compatible_content["meta_keywords"] = []
        
        if not isinstance(compatible_content["product_tags"], list):
            compatible_content["product_tags"] = []
        
        return compatible_content
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get status of SEO services"""
        return self.orchestrator.get_service_status()
    
    def validate_services(self) -> bool:
        """Validate all SEO services are operational"""
        return self.orchestrator.validate_services()