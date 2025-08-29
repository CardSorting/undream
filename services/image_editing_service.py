import logging
import base64
import asyncio
import aiohttp
from typing import Optional, Dict, Tuple, List
import fal_client

logger = logging.getLogger(__name__)

class ImageEditingService:
    """
    Service focused on image editing operations using FLUX.1 Kontext
    Handles context-aware image editing with natural language instructions
    """
    
    def __init__(self, fal_api_key: str):
        """Initialize FLUX.1 Kontext image editing service"""
        self.fal_api_key = fal_api_key
        # Set the FAL API key in the environment for fal_client
        import os
        os.environ['FAL_KEY'] = fal_api_key
    
    async def edit_image_with_reference(self, prompt: str, reference_images: List[Dict], 
                                       mask_file_id: Optional[str] = None) -> Optional[Dict]:
        """
        Edit an image using FLUX.1 Kontext with natural language instructions
        
        Args:
            prompt: Edit instruction - describe what you want to change
            reference_images: List of image data dicts with file_id and/or base64
            mask_file_id: Optional mask file ID (not used in Kontext)
            
        Returns:
            Dictionary with edited image data or None if failed
        """
        try:
            logger.info(f"Editing image with FLUX.1 Kontext: {prompt[:100]}")
            
            if not reference_images:
                logger.error("No reference images provided for editing")
                return None
            
            # Use the first reference image as the base image
            base_image = reference_images[0]
            image_url = await self._prepare_image_url(base_image)
            
            if not image_url:
                logger.error("Failed to prepare image URL for editing")
                return None
            
            # Call FLUX.1 Kontext API
            result = await self._call_flux_kontext_api(prompt, image_url)
            
            if not result:
                logger.warning("FLUX.1 Kontext editing failed - no data returned")
                return None
            
            # Download the edited image
            image_bytes = await self._download_image(result['images'][0]['url'])
            
            if not image_bytes:
                logger.error("Failed to download edited image")
                return None
            
            return {
                'image_bytes': image_bytes,
                'edit_instruction': prompt,
                'revised_prompt': result.get('prompt', prompt),
                'reference_count': len(reference_images),
                'has_mask': False,  # Kontext doesn't use masks
                'generation_method': 'flux_kontext',
                'seed': result.get('seed'),
                'safety_check': result.get('has_nsfw_concepts', [False])[0] if result.get('has_nsfw_concepts') else False
            }
            
        except Exception as e:
            logger.error(f"Error editing image with FLUX.1 Kontext: {e}")
            return None
    
    async def edit_existing_session_image(self, response_id: str, prompt: str) -> Optional[Dict]:
        """
        Edit existing image in an active session using FLUX.1 Kontext
        
        Args:
            response_id: Active session response ID (used as reference for image source)
            prompt: Edit instruction
            
        Returns:
            Dictionary with edited image data or None if failed
        """
        try:
            logger.info(f"Session-based editing not directly supported with FLUX.1 Kontext")
            logger.info("Please use /edit command with image upload for FLUX.1 Kontext editing")
            return None
            
        except Exception as e:
            logger.error(f"Error in session image editing: {e}")
            return None
    
    async def process_image_attachments(self, attachments) -> Tuple[List[Dict], Optional[str]]:
        """
        Process image attachments for FLUX.1 Kontext image editing
        
        Args:
            attachments: List of image attachment objects with url, filename, size attributes
            
        Returns:
            Tuple of (processed_images, error_message)
        """
        processed_images = []
        
        try:
            for attachment in attachments:
                # Validate attachment is an image
                if not self._is_valid_image_attachment(attachment):
                    return [], f"File {attachment.filename} is not a supported image format"
                
                # Download the image data
                image_data = await self._download_attachment(attachment)
                if not image_data:
                    return [], f"Failed to download attachment {attachment.filename}"
                
                # Convert to base64 for temporary storage
                base64_string = base64.b64encode(image_data).decode('utf-8')
                
                processed_images.append({
                    'base64': base64_string,
                    'filename': attachment.filename,
                    'size': attachment.size,
                    'content_type': getattr(attachment, 'content_type', 'image/png'),
                    'url': attachment.url  # Store original URL for potential direct use
                })
            
            logger.info(f"Successfully processed {len(processed_images)} attachments for FLUX.1 Kontext")
            return processed_images, None
            
        except Exception as e:
            logger.error(f"Error processing attachments: {e}")
            return [], f"Failed to process attachments: {str(e)}"
    
    def validate_edit_request(self, prompt: str, reference_images: List[Dict]) -> Tuple[bool, Optional[str]]:
        """
        Validate an image edit request
        
        Args:
            prompt: Edit instruction
            reference_images: List of reference images
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not prompt or not prompt.strip():
            return False, "Edit instruction cannot be empty"
        
        if not reference_images:
            return False, "At least one reference image is required for editing"
        
        if len(reference_images) > 10:  # Arbitrary limit
            return False, "Too many reference images (maximum 10 allowed)"
        
        # Validate each reference image
        for i, image in enumerate(reference_images):
            if not image.get('file_id') and not image.get('base64'):
                return False, f"Reference image {i+1} is missing both file_id and base64 data"
        
        return True, None
    
    def get_supported_image_formats(self) -> List[str]:
        """
        Get list of supported image formats for editing
        
        Returns:
            List of supported file extensions
        """
        return ['.png', '.jpg', '.jpeg', '.webp', '.gif']
    
    def get_max_file_size(self) -> int:
        """
        Get maximum file size for image editing
        
        Returns:
            Maximum file size in bytes
        """
        return 20 * 1024 * 1024  # 20MB limit
    
    async def _prepare_image_url(self, image_data: Dict) -> Optional[str]:
        """
        Prepare image URL for FLUX.1 Kontext API
        
        Args:
            image_data: Dictionary containing image data (base64, url, etc.)
            
        Returns:
            URL string or None if failed
        """
        try:
            # If we have a direct URL, use it
            if 'url' in image_data and image_data['url']:
                return image_data['url']
            
            # If we have base64 data, upload it to FAL
            if 'base64' in image_data and image_data['base64']:
                return await self._upload_base64_to_fal(image_data['base64'])
            
            logger.error("No valid image data found")
            return None
            
        except Exception as e:
            logger.error(f"Error preparing image URL: {e}")
            return None
    
    async def _upload_base64_to_fal(self, base64_data: str) -> Optional[str]:
        """
        Upload base64 image data to FAL storage
        
        Args:
            base64_data: Base64 encoded image data
            
        Returns:
            FAL storage URL or None if failed
        """
        try:
            # Decode base64 to bytes
            image_bytes = base64.b64decode(base64_data)
            
            # Create a temporary file and write the data
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_file.write(image_bytes)
                temp_file.flush()
                
                # Upload to FAL storage using file path
                from pathlib import Path
                file_path = Path(temp_file.name)
                
                def upload_file():
                    return fal_client.upload_file(file_path)
                
                loop = asyncio.get_event_loop()
                url = await loop.run_in_executor(None, upload_file)
                
                # Clean up temp file
                import os
                os.unlink(temp_file.name)
            
            logger.info(f"Successfully uploaded image to FAL: {url}")
            return url
            
        except Exception as e:
            logger.error(f"Error uploading image to FAL: {e}")
            return None
    
    async def _call_flux_kontext_api(self, prompt: str, image_url: str) -> Optional[Dict]:
        """
        Call FLUX.1 Kontext API for image editing
        
        Args:
            prompt: Edit instruction
            image_url: URL of the image to edit
            
        Returns:
            API response dictionary or None if failed
        """
        try:
            logger.info(f"Calling FLUX.1 Kontext API with prompt: {prompt[:100]}")
            
            # Prepare arguments for FLUX.1 Kontext
            arguments = {
                "prompt": prompt,
                "image_url": image_url,
                "guidance_scale": 3.5,
                "num_images": 1,
                "safety_tolerance": "2",
                "output_format": "jpeg",
                "sync_mode": True  # Wait for completion
            }
            
            # Call the API asynchronously
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: fal_client.subscribe(
                    "fal-ai/flux-pro/kontext",
                    arguments=arguments,
                    with_logs=True
                )
            )
            
            logger.info("FLUX.1 Kontext API call completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error calling FLUX.1 Kontext API: {e}")
            return None
    
    async def _download_image(self, image_url: str) -> Optional[bytes]:
        """
        Download image from URL or decode data URL
        
        Args:
            image_url: URL of the image to download or data URL
            
        Returns:
            Image bytes or None if failed
        """
        try:
            # Handle data URLs (data:image/jpeg;base64,...)
            if image_url.startswith('data:'):
                import base64
                import re
                
                # Extract base64 data from data URL
                match = re.match(r'data:image/[^;]+;base64,(.+)', image_url)
                if match:
                    base64_data = match.group(1)
                    image_data = base64.b64decode(base64_data)
                    logger.info(f"Successfully decoded data URL image ({len(image_data)} bytes)")
                    return image_data
                else:
                    logger.error("Invalid data URL format")
                    return None
            
            # Handle regular HTTP/HTTPS URLs
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as response:
                    if response.status == 200:
                        image_data = await response.read()
                        logger.info(f"Successfully downloaded image ({len(image_data)} bytes)")
                        return image_data
                    else:
                        logger.error(f"Failed to download image: HTTP {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Error downloading image: {e}")
            return None
    
    async def _download_attachment(self, attachment) -> Optional[bytes]:
        """
        Download image attachment
        
        Args:
            attachment: Image attachment object with url attribute
            
        Returns:
            Image bytes or None if failed
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(attachment.url) as response:
                    if response.status == 200:
                        return await response.read()
                    else:
                        logger.error(f"Failed to download attachment: HTTP {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Error downloading attachment: {e}")
            return None
    
    def _is_valid_image_attachment(self, attachment) -> bool:
        """
        Check if image attachment is valid
        
        Args:
            attachment: Image attachment object with filename, size attributes
            
        Returns:
            True if valid image, False otherwise
        """
        try:
            # Check file extension
            filename = attachment.filename.lower()
            valid_extensions = ['.png', '.jpg', '.jpeg', '.webp', '.gif']
            
            if not any(filename.endswith(ext) for ext in valid_extensions):
                return False
            
            # Check file size
            if attachment.size > self.get_max_file_size():
                return False
            
            # Check content type if available
            content_type = getattr(attachment, 'content_type', '')
            if content_type and not content_type.startswith('image/'):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating image attachment: {e}")
            return False