import logging
import base64
import aiohttp
from typing import Optional, BinaryIO
from openai import OpenAI
import tempfile
import os

logger = logging.getLogger(__name__)

class FileManager:
    """Handles file operations for API uploads and OpenAI Files API"""
    
    def __init__(self, openai_api_key: str):
        """
        Initialize file manager
        
        Args:
            openai_api_key: OpenAI API key for Files API
        """
        self.client = OpenAI(api_key=openai_api_key)
    
    async def download_image_attachment(self, attachment_url: str) -> Optional[bytes]:
        """
        Download an image attachment
        
        Args:
            attachment_url: URL of the image attachment
            
        Returns:
            File bytes or None if failed
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(attachment_url) as response:
                    if response.status == 200:
                        return await response.read()
                    else:
                        logger.error(f"Failed to download attachment: HTTP {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Error downloading attachment: {e}")
            return None
    
    def create_openai_file(self, file_bytes: bytes, filename: str = "image.png") -> Optional[str]:
        """
        Create a file in OpenAI's Files API
        
        Args:
            file_bytes: File content as bytes
            filename: Name for the file
            
        Returns:
            File ID or None if failed
        """
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{filename.split('.')[-1]}") as temp_file:
                temp_file.write(file_bytes)
                temp_file_path = temp_file.name
            
            try:
                # Upload to OpenAI
                with open(temp_file_path, "rb") as file_obj:
                    result = self.client.files.create(
                        file=file_obj,
                        purpose="vision"
                    )
                
                logger.info(f"Created OpenAI file: {result.id}")
                return result.id
                
            finally:
                # Clean up temporary file
                os.unlink(temp_file_path)
                
        except Exception as e:
            logger.error(f"Error creating OpenAI file: {e}")
            return None
    
    def encode_image_to_base64(self, file_bytes: bytes) -> str:
        """
        Encode image bytes to base64 string
        
        Args:
            file_bytes: Image file bytes
            
        Returns:
            Base64 encoded string
        """
        return base64.b64encode(file_bytes).decode('utf-8')
    
    def validate_image_file(self, file_bytes: bytes, max_size_mb: int = 50) -> tuple[bool, str]:
        """
        Validate image file
        
        Args:
            file_bytes: File bytes to validate
            max_size_mb: Maximum file size in MB
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file size
        size_mb = len(file_bytes) / (1024 * 1024)
        if size_mb > max_size_mb:
            return False, f"File too large: {size_mb:.1f}MB (max: {max_size_mb}MB)"
        
        # Check if it looks like an image (basic check)
        image_headers = [
            b'\xFF\xD8\xFF',  # JPEG
            b'\x89PNG\r\n\x1a\n',  # PNG
            b'GIF87a',  # GIF87a
            b'GIF89a',  # GIF89a
            b'RIFF',  # WebP (starts with RIFF)
        ]
        
        is_image = any(file_bytes.startswith(header) for header in image_headers)
        
        if not is_image:
            return False, "File doesn't appear to be a valid image format"
        
        return True, ""
    
    async def process_image_attachment(self, attachment) -> tuple[Optional[str], Optional[str], Optional[str]]:
        """
        Process image attachment for OpenAI use
        
        Args:
            attachment: Image attachment object with url, filename attributes
            
        Returns:
            Tuple of (file_id, base64_string, error_message)
        """
        try:
            # Download the attachment
            file_bytes = await self.download_image_attachment(attachment.url)
            if not file_bytes:
                return None, None, "Failed to download attachment"
            
            # Validate the file
            is_valid, error_msg = self.validate_image_file(file_bytes)
            if not is_valid:
                return None, None, error_msg
            
            # Create OpenAI file
            file_id = self.create_openai_file(file_bytes, attachment.filename)
            if not file_id:
                return None, None, "Failed to upload file to OpenAI"
            
            # Also create base64 version for flexibility
            base64_string = self.encode_image_to_base64(file_bytes)
            
            return file_id, base64_string, None
            
        except Exception as e:
            logger.error(f"Error processing image attachment: {e}")
            return None, None, f"Error processing attachment: {str(e)}"