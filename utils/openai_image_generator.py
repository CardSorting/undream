import asyncio
import logging
import base64
from typing import Optional, Dict
from openai import AsyncOpenAI
import os

logger = logging.getLogger(__name__)

class OpenAIImageGenerator:
    """Handles AI image generation using OpenAI's gpt-image-1 model"""
    
    def __init__(self, api_key: str):
        """
        Initialize the OpenAI image generator
        
        Args:
            api_key: OpenAI API key
        """
        if not api_key:
            raise ValueError("OpenAI API key is required")
            
        self.client = AsyncOpenAI(api_key=api_key)
        
        # Image generation settings
        self.model = "gpt-image-1"
        self.default_size = "1024x1024"  # Default square format
        self.quality = "high"
        self.output_format = "png"
        self.background = "auto"
        self.output_compression = 100
        
        # Aspect ratio to pixel size mapping for gpt-image-1
        self.aspect_ratio_to_size = {
            "1:1": "1024x1024",      # Square
            "16:9": "1536x1024",     # Landscape widescreen
            "9:16": "1024x1536",     # Portrait tall
            "4:3": "1536x1024",      # Standard landscape (using landscape format)
            "3:4": "1024x1536"       # Standard portrait (using portrait format)
        }
        
    async def generate_image(self, prompt: str, aspect_ratio: str = None) -> Optional[Dict]:
        """
        Generate an image using OpenAI gpt-image-1
        
        Args:
            prompt: Text prompt describing the desired image
            aspect_ratio: Optional aspect ratio (e.g., "9:16", "16:9", "1:1")
            
        Returns:
            Dictionary with image data (bytes) and metadata, or None if failed
        """
        try:
            # Validate prompt
            if not prompt or len(prompt.strip()) < 3:
                logger.error("Invalid prompt provided")
                return None
                
            # OpenAI gpt-image-1 supports up to 32,000 characters
            if len(prompt) > 32000:
                logger.error("Prompt too long for gpt-image-1")
                return None
            
            # Clean and prepare prompt
            cleaned_prompt = self._clean_prompt(prompt)
            
            # Determine image size based on aspect ratio
            size = self._get_size_for_aspect_ratio(aspect_ratio)
            
            logger.info(f"Generating image with gpt-image-1, size: {size}, prompt: {cleaned_prompt[:100]}...")
            
            # Generate image using OpenAI gpt-image-1
            # Note: gpt-image-1 always returns base64, doesn't support response_format parameter
            response = await self.client.images.generate(
                model=self.model,
                prompt=cleaned_prompt,
                n=1,  # Generate 1 image
                size=size,
                quality=self.quality,
                output_format=self.output_format,
                background=self.background,
                output_compression=self.output_compression
            )
            
            if response.data and len(response.data) > 0:
                # Decode base64 image data
                image_b64 = response.data[0].b64_json
                image_bytes = base64.b64decode(image_b64)
                
                image_data = {
                    'image_bytes': image_bytes,
                    'revised_prompt': cleaned_prompt,  # gpt-image-1 doesn't revise prompts
                    'aspect_ratio': aspect_ratio or "1:1",
                    'size': size,
                    'model': self.model,
                    'quality': self.quality
                }
                
                logger.info(f"Image generated successfully with size {size}")
                return image_data
            else:
                logger.error("No image data returned from OpenAI")
                return None
                
        except Exception as e:
            logger.error(f"Error generating image with gpt-image-1: {e}")
            return None
    
    def _get_size_for_aspect_ratio(self, aspect_ratio: str = None) -> str:
        """
        Convert aspect ratio to pixel dimensions for gpt-image-1
        
        Args:
            aspect_ratio: Desired aspect ratio
            
        Returns:
            Pixel size string (e.g., "1024x1024")
        """
        if not aspect_ratio:
            return self.default_size
            
        # Map aspect ratio to available gpt-image-1 sizes
        size = self.aspect_ratio_to_size.get(aspect_ratio, self.default_size)
        
        logger.info(f"Mapped aspect ratio {aspect_ratio} to size {size}")
        return size
    
    def _clean_prompt(self, prompt: str) -> str:
        """
        Clean and validate the prompt for gpt-image-1
        
        Args:
            prompt: Raw user prompt
            
        Returns:
            Cleaned prompt
        """
        # Basic cleaning
        cleaned = prompt.strip()
        
        # Remove potentially problematic content
        banned_words = [
            'nsfw', 'nude', 'naked', 'sex', 'porn', 'explicit',
            'gore', 'violence', 'blood', 'death', 'kill'
        ]
        
        cleaned_lower = cleaned.lower()
        for word in banned_words:
            if word in cleaned_lower:
                logger.warning(f"Potentially inappropriate content detected in prompt")
                break
        
        # Ensure prompt isn't too long (32,000 character limit for gpt-image-1)
        if len(cleaned) > 32000:
            cleaned = cleaned[:32000].rsplit(' ', 1)[0]  # Cut at word boundary
            
        # Add explicit image generation instruction for better results
        if not any(word in cleaned_lower for word in ['image', 'picture', 'photo', 'generate', 'create', 'draw']):
            cleaned = f"Create a detailed image of {cleaned}"
            
        return cleaned
    
    async def test_connection(self) -> bool:
        """
        Test the OpenAI API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Simple test generation
            response = await self.generate_image("a simple test image of a blue circle")
            return response is not None
            
        except Exception as e:
            logger.error(f"OpenAI connection test failed: {e}")
            return False
    
    def update_settings(self, quality: str = None, output_format: str = None, background: str = None):
        """
        Update image generation settings for gpt-image-1
        
        Args:
            quality: Image quality (high, medium, low, auto)
            output_format: Output format (png, jpeg, webp)
            background: Background setting (transparent, opaque, auto)
        """
        if quality and quality in ["high", "medium", "low", "auto"]:
            self.quality = quality
            logger.info(f"Updated quality to {quality}")
            
        if output_format and output_format in ["png", "jpeg", "webp"]:
            self.output_format = output_format
            logger.info(f"Updated output format to {output_format}")
            
        if background and background in ["transparent", "opaque", "auto"]:
            self.background = background
            logger.info(f"Updated background to {background}")
    
    def get_supported_aspect_ratios(self) -> list:
        """
        Get list of supported aspect ratios
        
        Returns:
            List of supported aspect ratio strings
        """
        return list(self.aspect_ratio_to_size.keys())
    
    def get_available_sizes(self) -> list:
        """
        Get list of available pixel sizes for gpt-image-1
        
        Returns:
            List of available size strings
        """
        return ["1024x1024", "1536x1024", "1024x1536"]