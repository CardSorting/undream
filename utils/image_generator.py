import asyncio
import logging
from typing import Optional, Dict
from utils.qwen_image_generator import QwenImageGenerator

logger = logging.getLogger(__name__)

class ImageGenerator:
    """Handles AI image generation using Replicate's qwen/qwen-image model"""
    
    def __init__(self, api_key: str):
        """
        Initialize the image generator
        
        Args:
            api_key: Replicate API key for qwen/qwen-image
        """
        if not api_key:
            raise ValueError("Replicate API key is required")
            
        # Use qwen/qwen-image instead of Seedream
        self.qwen_generator = QwenImageGenerator(api_key)
        
        # Image generation settings (for backward compatibility)
        self.model = "qwen/qwen-image"  # Using qwen/qwen-image
        self.aspect_ratio = "16:9"  # 1:1, 3:4, 4:3, 9:16, 16:9
        self.number_of_images = 1
        self.person_generation = "allow_adult"  # Kept for compatibility
        
    async def generate_image(self, prompt: str, aspect_ratio: str = None) -> Optional[Dict]:
        """
        Generate an image using qwen/qwen-image
        
        Args:
            prompt: Text prompt describing the desired image
            aspect_ratio: Optional aspect ratio (e.g., "9:16", "16:9", "1:1")
            
        Returns:
            Dictionary with image data (bytes) and metadata, or None if failed
        """
        try:
            # Use provided aspect ratio or default
            current_aspect_ratio = aspect_ratio or self.aspect_ratio
            
            logger.info(f"Generating image with qwen/qwen-image, aspect ratio: {current_aspect_ratio}")
            
            # Delegate to Qwen generator
            result = await self.qwen_generator.generate_image(prompt, current_aspect_ratio)
            
            if result:
                # Check if result contains an error instead of image data
                if isinstance(result, dict) and 'error' in result:
                    logger.warning(f"qwen/qwen-image generation error: {result.get('error')}")
                    # Return the error info for handling upstream
                    return result
                elif isinstance(result, dict) and 'image_bytes' in result:
                    # Ensure backward compatibility with existing code
                    image_data = {
                        'image_bytes': result['image_bytes'],
                        'revised_prompt': result.get('revised_prompt', prompt),
                        'aspect_ratio': current_aspect_ratio,
                        'model': self.model,
                        'size': result.get('size', '1024x1024'),
                        'quality': result.get('quality', 'high')
                    }
                    
                    logger.info(f"Image generated successfully with qwen/qwen-image")
                    return image_data
                else:
                    logger.error("Invalid result format from qwen/qwen-image")
                    return None
            else:
                logger.error("No image data returned from qwen/qwen-image")
                return None
                
        except Exception as e:
            logger.error(f"Error generating image with qwen/qwen-image: {e}")
            return None
    
    async def test_connection(self) -> bool:
        """
        Test the Replicate API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Delegate to Qwen generator
            return await self.qwen_generator.test_connection()
            
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def update_settings(self, aspect_ratio: str = None, quality: str = None, output_format: str = None):
        """
        Update image generation settings for qwen/qwen-image
        
        Args:
            aspect_ratio: Image aspect ratio (1:1, 3:4, 4:3, 9:16, 16:9)
            quality: Image quality (high, medium, low, auto)
            output_format: Output format (png, jpeg, webp)
        """
        if aspect_ratio and aspect_ratio in ["1:1", "3:4", "4:3", "9:16", "16:9"]:
            self.aspect_ratio = aspect_ratio
            logger.info(f"Updated aspect ratio to {aspect_ratio}")
            
        # Delegate to Qwen generator for quality and format settings
        if quality or output_format:
            self.qwen_generator.update_settings(quality=quality, output_format=output_format)
    
    def get_supported_aspect_ratios(self) -> list:
        """
        Get list of supported aspect ratios
        
        Returns:
            List of supported aspect ratio strings
        """
        return self.qwen_generator.get_supported_aspect_ratios()
    
    def get_available_sizes(self) -> list:
        """
        Get list of available pixel sizes for qwen/qwen-image
        
        Returns:
            List of available size strings
        """
        return self.qwen_generator.get_available_sizes()