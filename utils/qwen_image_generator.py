import asyncio
import logging
import replicate
from typing import Optional, Dict
import io
import requests
import os

logger = logging.getLogger(__name__)

class QwenImageGenerator:
    """Handles AI image generation using Replicate's qwen/qwen-image model"""
    
    def __init__(self, api_key: str):
        """
        Initialize the Qwen image generator
        
        Args:
            api_key: Replicate API key
        """
        if not api_key:
            raise ValueError("Replicate API key is required")
            
        # Set up Replicate with explicit token
        # Handle case where API key might contain export command
        if api_key.startswith('export'):
            # Extract actual token from "export REPLICATE_API_TOKEN=r8_..."
            self.api_key = api_key.split('=')[-1].strip()
        else:
            self.api_key = api_key
            
        os.environ['REPLICATE_API_TOKEN'] = self.api_key
        self.client = replicate
        self.model = "qwen/qwen-image"
        
        # qwen/qwen-image doesn't use specific aspect ratio sizes, it generates standard sizes
        self.aspect_ratio_sizes = {
            "1:1": {"width": 1024, "height": 1024},
            "16:9": {"width": 1024, "height": 576}, 
            "9:16": {"width": 576, "height": 1024},
            "4:3": {"width": 1024, "height": 768},
            "3:4": {"width": 768, "height": 1024}
        }
        
        # Valid aspect ratios for qwen/qwen-image API
        self.valid_aspect_ratios = list(self.aspect_ratio_sizes.keys())
        
        logger.info("Qwen image generator initialized with model: %s", self.model)
    
    async def generate_image(self, prompt: str, aspect_ratio: str = "16:9") -> Optional[Dict]:
        """
        Generate an image using qwen/qwen-image
        
        Args:
            prompt: Text prompt describing the desired image
            aspect_ratio: Aspect ratio (e.g., "9:16", "16:9", "1:1")
            
        Returns:
            Dictionary with image data (bytes) and metadata, or None if failed
        """
        try:
            # Validate aspect ratio
            if aspect_ratio not in self.valid_aspect_ratios:
                logger.warning(f"Invalid aspect ratio {aspect_ratio}, using 16:9")
                aspect_ratio = "16:9"
            
            logger.info(f"Generating image with qwen/qwen-image, aspect ratio: {aspect_ratio}")
            
            # Prepare input for qwen/qwen-image with all available parameters
            input_data = {
                "prompt": prompt,
                "go_fast": True,
                "guidance": 4,
                "aspect_ratio": aspect_ratio,
                "output_format": "webp",
                "enhance_prompt": False,
                "output_quality": 80,
                "num_inference_steps": 50
            }
            
            # Run the model asynchronously 
            loop = asyncio.get_event_loop()
            output = await loop.run_in_executor(
                None,
                lambda: self.client.run(self.model, input=input_data)
            )
            
            if output:
                # Handle output format from qwen/qwen-image (should be a list of FileOutput objects)
                image_bytes = None
                image_url = None
                
                # qwen/qwen-image returns a list, get the first item and use .read() method
                if isinstance(output, list) and len(output) > 0:
                    item = output[0]
                    # Use the .read() method to get image bytes directly
                    if hasattr(item, 'read'):
                        logger.info("Reading image data directly from qwen/qwen-image FileOutput")
                        
                        # Read the image bytes in executor to avoid blocking
                        loop = asyncio.get_event_loop()
                        image_bytes = await loop.run_in_executor(None, item.read)
                        
                        if image_bytes:
                            result = {
                                'image_bytes': image_bytes,
                                'revised_prompt': prompt,  # qwen/qwen-image doesn't revise prompts
                                'aspect_ratio': aspect_ratio,
                                'model': self.model,
                                'quality': 'high'
                            }
                            
                            logger.info(f"Image generated successfully with qwen/qwen-image, size: {len(image_bytes)} bytes")
                            return result
                        else:
                            logger.error("Failed to read image data from qwen/qwen-image")
                            return None
                    elif hasattr(item, 'url'):
                        # Fallback to URL method if read() not available
                        image_url = item.url()
                        logger.info(f"Fallback: downloading from URL: {image_url}")
                        image_bytes = await self._download_image(image_url)
                        
                        if image_bytes:
                            result = {
                                'image_bytes': image_bytes,
                                'revised_prompt': prompt,
                                'aspect_ratio': aspect_ratio,
                                'model': self.model,
                                'quality': 'high'
                            }
                            
                            logger.info(f"Image generated successfully with qwen/qwen-image, size: {len(image_bytes)} bytes")
                            return result
                        else:
                            logger.error("Failed to download image from qwen/qwen-image")
                            return None
                    else:
                        logger.error("qwen/qwen-image output item has no read() or url() method")
                        return None
                else:
                    logger.error("qwen/qwen-image returned unexpected output format")
                    return None
            else:
                logger.error("No output returned from qwen/qwen-image")
                return None
                
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error generating image with qwen/qwen-image: {e}")
            
            # Check for specific service unavailability errors
            if "503" in error_msg or "Service Unavailable" in error_msg:
                logger.warning("qwen/qwen-image service is temporarily unavailable (503)")
                # Return a more informative error for 503 errors
                return {
                    'error': 'service_unavailable',
                    'message': 'The AI image generation service is temporarily busy. Please try again in a few moments.',
                    'retry_suggested': True
                }
            elif "429" in error_msg or "rate limit" in error_msg.lower():
                logger.warning("qwen/qwen-image API rate limit exceeded")
                return {
                    'error': 'rate_limited',
                    'message': 'Image generation is temporarily rate limited. Please wait a moment and try again.',
                    'retry_suggested': True
                }
            elif "401" in error_msg or "unauthorized" in error_msg.lower():
                logger.error("qwen/qwen-image API authentication failed")
                return {
                    'error': 'auth_failed',
                    'message': 'Image generation authentication failed. Please contact support.',
                    'retry_suggested': False
                }
            else:
                # Generic error
                return {
                    'error': 'generation_failed',
                    'message': 'Image generation failed due to an unexpected error. Please try again.',
                    'retry_suggested': True
                }
            
            return None
    
    async def _download_image(self, image_url: str) -> Optional[bytes]:
        """
        Download image from URL with robust error handling
        
        Args:
            image_url: URL of the generated image
            
        Returns:
            Image bytes or None if failed
        """
        try:
            import requests
            from requests.adapters import HTTPAdapter
            from urllib3.util.retry import Retry
            
            # Create session with retry strategy
            session = requests.Session()
            retry_strategy = Retry(
                total=3,
                backoff_factor=1,
                status_forcelist=[429, 500, 502, 503, 504],
            )
            adapter = HTTPAdapter(max_retries=retry_strategy)
            session.mount("http://", adapter)
            session.mount("https://", adapter)
            
            logger.info(f"Downloading image from: {image_url}")
            
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: session.get(image_url, timeout=30, stream=True)
            )
            
            if response.status_code == 200:
                # Read content in chunks to handle large images
                image_data = b''
                for chunk in response.iter_content(chunk_size=8192):
                    image_data += chunk
                
                logger.info(f"Successfully downloaded {len(image_data)} bytes")
                
                # Validate it's a valid image format
                if image_data.startswith(b'\xff\xd8'):  # JPEG
                    logger.info("✅ Valid JPEG format detected")
                elif image_data.startswith(b'\x89PNG'):  # PNG
                    logger.info("✅ Valid PNG format detected")
                else:
                    logger.warning("⚠️ Unknown image format, proceeding anyway")
                
                return image_data
            else:
                logger.error(f"Failed to download image, status code: {response.status_code}")
                logger.error(f"Response headers: {dict(response.headers)}")
                return None
                
        except Exception as e:
            logger.error(f"Error downloading image: {e}")
            # Handle binary data safely in logging
            if isinstance(image_url, bytes):
                logger.error(f"Image URL is binary data (length: {len(image_url)} bytes)")
            else:
                logger.error(f"Image URL: {image_url}")
            logger.error(f"Error type: {type(e).__name__}")
            logger.error("Failed to download image from qwen/qwen-image")
            return None
    
    async def test_connection(self) -> bool:
        """
        Test the Replicate API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Test with a simple prompt
            test_prompt = "a simple red circle"
            
            loop = asyncio.get_event_loop()
            output = await loop.run_in_executor(
                None,
                lambda: self.client.run(
                    self.model,
                    input={
                        "prompt": test_prompt,
                        "go_fast": True,
                        "guidance": 4,
                        "aspect_ratio": "1:1",
                        "output_format": "webp",
                        "enhance_prompt": False,
                        "output_quality": 80,
                        "num_inference_steps": 20
                    }
                )
            )
            
            if output:
                logger.info("qwen/qwen-image API connection test successful")
                return True
            else:
                logger.error("qwen/qwen-image API connection test failed - no output")
                return False
                
        except Exception as e:
            logger.error(f"qwen/qwen-image API connection test failed: {e}")
            return False
    
    def update_settings(self, quality: Optional[str] = None, output_format: Optional[str] = None):
        """
        Update image generation settings
        
        Args:
            quality: Image quality (high, medium, low)
            output_format: Output format (jpg, png, webp)
        """
        # Settings are passed per request in Seedream, so we just log the update
        if quality:
            logger.info(f"Quality setting updated to: {quality}")
        if output_format:
            logger.info(f"Output format setting updated to: {output_format}")
    
    def get_supported_aspect_ratios(self) -> list:
        """
        Get list of supported aspect ratios
        
        Returns:
            List of supported aspect ratio strings
        """
        return self.valid_aspect_ratios.copy()
    
    def get_available_sizes(self) -> list:
        """
        Get list of available size strings for each aspect ratio
        
        Returns:
            List of available size strings
        """
        return [f"{params['width']}x{params['height']}" for params in self.aspect_ratio_sizes.values()]