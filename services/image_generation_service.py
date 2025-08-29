import logging
from typing import Optional, Dict, Tuple
from utils.image_generator import ImageGenerator

logger = logging.getLogger(__name__)

class ImageGenerationService:
    """
    Service focused solely on image generation operations
    Handles different image generators and generation strategies
    """
    
    def __init__(self, openai_api_key: str):
        """Initialize image generation service with qwen/qwen-image"""
        self.image_generator = ImageGenerator(openai_api_key)
    
    async def generate_new_image(self, prompt: str, aspect_ratio: str = "16:9") -> Optional[Dict]:
        """
        Generate a new image with specified parameters
        
        Args:
            prompt: Image generation prompt
            aspect_ratio: Desired aspect ratio (default: 16:9)
            
        Returns:
            Dictionary with image data or None if failed
        """
        try:
            logger.info(f"Generating new image with {aspect_ratio} aspect ratio: {prompt[:100]}...")
            
            image_data = await self.image_generator.generate_image(prompt, aspect_ratio)
            
            if not image_data:
                logger.warning("Image generation failed - no data returned")
                return None
            
            # Check if image_data contains an error instead of image bytes
            if isinstance(image_data, dict) and 'error' in image_data:
                logger.warning(f"Image generation failed with error: {image_data.get('error')}")
                # Return error information for upstream handling
                return {
                    'error': image_data.get('error'),
                    'message': image_data.get('message', 'Image generation failed'),
                    'retry_suggested': image_data.get('retry_suggested', True)
                }
            
            return {
                'image_bytes': image_data['image_bytes'],
                'prompt': prompt,
                'revised_prompt': image_data.get('revised_prompt', prompt),
                'aspect_ratio': aspect_ratio,
                'generation_method': 'qwen'
            }
            
        except Exception as e:
            logger.error(f"Error generating image: {e}")
            return None
    
    async def generate_style_transformation(self, original_prompt: str, style: str) -> Optional[Dict]:
        """
        Generate a style-transformed version of an image
        
        Args:
            original_prompt: Original image prompt
            style: Style to apply
            
        Returns:
            Dictionary with transformed image data or None if failed
        """
        try:
            style_prompt = self._build_style_prompt(original_prompt, style)
            logger.info(f"Generating {style} style transformation")
            
            image_data = await self.image_generator.generate_image(style_prompt)
            
            if not image_data:
                return None
            
            return {
                'image_bytes': image_data['image_bytes'],
                'original_prompt': original_prompt,
                'style_prompt': style_prompt,
                'style_applied': style,
                'generation_method': 'gemini_style'
            }
            
        except Exception as e:
            logger.error(f"Error generating style transformation: {e}")
            return None
    
    def _build_style_prompt(self, original_prompt: str, style: str) -> str:
        """Build style-specific prompt for image generation"""
        style_templates = {
            "pop_art": "Transform this into vibrant pop art style with bold colors, high contrast, and comic book aesthetics: {prompt}",
            "classical": "Recreate this in classical fine art painting style with realistic details and traditional techniques: {prompt}",
            "sci_fi": "Transform this into a futuristic sci-fi style with neon lights, cyberpunk elements, and high-tech aesthetics: {prompt}",
            "pixel": "Convert this into detailed pixel art style with retro gaming aesthetics and blocky, pixelated appearance: {prompt}",
            "anime": "Transform this into anime/manga art style with characteristic large eyes, expressive features, and Japanese animation aesthetics: {prompt}",
            "cartoon": "Convert this into playful cartoon style with simplified shapes, bright colors, and animated character aesthetics: {prompt}"
        }
        
        template = style_templates.get(style, "Apply {style} artistic style to: {prompt}")
        return template.format(prompt=original_prompt, style=style)