"""
Mockup System Processors - SOLID Principle: Single Responsibility
Specialized processors for handling images and metadata
"""

import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime

from .interfaces import MockupProcessorInterface
from .models import MockupResult, MockupContext

logger = logging.getLogger(__name__)


class MockupImageProcessor(MockupProcessorInterface):
    """
    Processor for image-related operations - SOLID: Single Responsibility
    Handles image validation, optimization, and format conversion
    """
    
    def __init__(self, max_size: int = 10 * 1024 * 1024, quality: int = 85):
        self.max_size = max_size  # 10MB default
        self.quality = quality  # JPEG quality
        self.supported_formats = ['JPEG', 'PNG', 'WEBP']
    
    async def process(self, data: Union[bytes, MockupResult]) -> Union[bytes, MockupResult]:
        """Process image data or mockup result"""
        if isinstance(data, MockupResult):
            return await self._process_result_image(data)
        elif isinstance(data, bytes):
            return await self._process_image_bytes(data)
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
    
    def can_process(self, data: Any) -> bool:
        """Check if processor can handle the data"""
        return isinstance(data, (bytes, MockupResult))
    
    async def _process_result_image(self, result: MockupResult) -> MockupResult:
        """Process image in mockup result"""
        if not result.success or not result.image_bytes:
            return result
        
        try:
            # Process the image bytes
            processed_bytes = await self._process_image_bytes(result.image_bytes)
            
            # Update result with processed image
            result.image_bytes = processed_bytes
            
            # Add processing metadata
            if 'image_processing' not in result.metadata:
                result.metadata['image_processing'] = {}
            
            result.metadata['image_processing'].update({
                'processed_at': datetime.utcnow().isoformat(),
                'original_size': len(result.image_bytes) if result.image_bytes else 0,
                'processed_size': len(processed_bytes),
                'processor': 'MockupImageProcessor'
            })
            
            logger.debug(f"Processed image in result {result.job_id}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to process image in result {result.job_id}: {str(e)}")
            result.warnings.append(f"Image processing failed: {str(e)}")
            return result
    
    async def _process_image_bytes(self, image_bytes: bytes) -> bytes:
        """Process raw image bytes"""
        if len(image_bytes) == 0:
            raise ValueError("Empty image data")
        
        # Basic validation
        if not self._is_valid_image_format(image_bytes):
            raise ValueError("Unsupported image format")
        
        # Size check
        if len(image_bytes) > self.max_size:
            logger.warning(f"Image size {len(image_bytes)} exceeds maximum {self.max_size}")
            # In a real implementation, you might want to resize the image
            # For now, we'll just log a warning and return as-is
        
        # For this implementation, we'll return the image as-is
        # In a full implementation, you might want to:
        # - Optimize JPEG quality
        # - Convert formats
        # - Resize images
        # - Add watermarks
        
        return image_bytes
    
    def _is_valid_image_format(self, image_bytes: bytes) -> bool:
        """Check if image format is supported"""
        if len(image_bytes) < 8:
            return False
        
        # Check common image format signatures
        if image_bytes.startswith(b'\xff\xd8\xff'):  # JPEG
            return True
        elif image_bytes.startswith(b'\x89PNG\r\n\x1a\n'):  # PNG
            return True
        elif image_bytes.startswith(b'RIFF') and b'WEBP' in image_bytes[:12]:  # WEBP
            return True
        elif image_bytes.startswith((b'GIF87a', b'GIF89a')):  # GIF
            return True
        
        return False
    
    def get_image_info(self, image_bytes: bytes) -> Dict[str, Any]:
        """Get basic image information"""
        info = {
            'size': len(image_bytes),
            'format': 'UNKNOWN',
            'valid': False
        }
        
        if self._is_valid_image_format(image_bytes):
            info['valid'] = True
            
            # Detect format
            if image_bytes.startswith(b'\xff\xd8\xff'):
                info['format'] = 'JPEG'
            elif image_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
                info['format'] = 'PNG'
            elif image_bytes.startswith(b'RIFF') and b'WEBP' in image_bytes[:12]:
                info['format'] = 'WEBP'
            elif image_bytes.startswith((b'GIF87a', b'GIF89a')):
                info['format'] = 'GIF'
        
        return info


class MockupMetadataProcessor(MockupProcessorInterface):
    """
    Processor for metadata operations - SOLID: Single Responsibility
    Handles metadata enrichment, standardization, and validation
    """
    
    def __init__(self):
        self.standard_fields = {
            'generated_at': datetime,
            'generator_id': str,
            'category': str,
            'aspect_ratio': str,
            'user_id': int,
            'user_name': str,
            'processing_time': float,
            'success': bool
        }
    
    async def process(self, data: Union[MockupResult, MockupContext]) -> Union[MockupResult, MockupContext]:
        """Process metadata in result or context"""
        if isinstance(data, MockupResult):
            return await self._process_result_metadata(data)
        elif isinstance(data, MockupContext):
            return await self._process_context_metadata(data)
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
    
    def can_process(self, data: Any) -> bool:
        """Check if processor can handle the data"""
        return isinstance(data, (MockupResult, MockupContext))
    
    async def _process_result_metadata(self, result: MockupResult) -> MockupResult:
        """Process and enrich result metadata"""
        try:
            # Ensure metadata exists
            if result.metadata is None:
                result.metadata = {}
            
            # Add standard metadata
            result.metadata.update({
                'processed_at': datetime.utcnow().isoformat(),
                'success': result.success,
                'generator_id': result.generator_id,
                'processing_time': result.processing_time,
                'job_id': result.job_id
            })
            
            # Add image metadata if available
            if result.image_bytes:
                image_info = self._get_image_metadata(result.image_bytes)
                result.metadata['image_info'] = image_info
            
            # Validate and clean metadata
            result.metadata = self._validate_and_clean_metadata(result.metadata)
            
            logger.debug(f"Processed metadata for result {result.job_id}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to process result metadata: {str(e)}")
            result.warnings.append(f"Metadata processing failed: {str(e)}")
            return result
    
    async def _process_context_metadata(self, context: MockupContext) -> MockupContext:
        """Process and enrich context metadata"""
        try:
            # Ensure metadata exists
            if context.metadata is None:
                context.metadata = {}
            
            # Add standard context metadata
            context.metadata.update({
                'context_created_at': datetime.utcnow().isoformat(),
                'category': context.category.value,
                'aspect_ratio': context.aspect_ratio.value,
                'user_id': context.user_id,
                'user_name': context.user_name,
                'prompt_length': len(context.original_prompt),
                'image_size': len(context.base_image_bytes)
            })
            
            # Add image metadata
            image_info = self._get_image_metadata(context.base_image_bytes)
            context.metadata['base_image_info'] = image_info
            
            # Add prompt analysis
            prompt_analysis = self._analyze_prompt(context.original_prompt)
            context.metadata['prompt_analysis'] = prompt_analysis
            
            # Validate and clean metadata
            context.metadata = self._validate_and_clean_metadata(context.metadata)
            
            logger.debug(f"Processed metadata for context (user: {context.user_name})")
            return context
            
        except Exception as e:
            logger.error(f"Failed to process context metadata: {str(e)}")
            return context
    
    def _get_image_metadata(self, image_bytes: bytes) -> Dict[str, Any]:
        """Extract basic image metadata"""
        metadata = {
            'size_bytes': len(image_bytes),
            'format': 'UNKNOWN',
            'is_valid': False
        }
        
        if len(image_bytes) >= 8:
            # Detect format
            if image_bytes.startswith(b'\xff\xd8\xff'):
                metadata['format'] = 'JPEG'
                metadata['is_valid'] = True
            elif image_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
                metadata['format'] = 'PNG'
                metadata['is_valid'] = True
                
                # Extract PNG dimensions
                if len(image_bytes) >= 24:
                    width = int.from_bytes(image_bytes[16:20], 'big')
                    height = int.from_bytes(image_bytes[20:24], 'big')
                    metadata['width'] = width
                    metadata['height'] = height
            elif image_bytes.startswith(b'RIFF') and b'WEBP' in image_bytes[:12]:
                metadata['format'] = 'WEBP'
                metadata['is_valid'] = True
        
        return metadata
    
    def _analyze_prompt(self, prompt: str) -> Dict[str, Any]:
        """Analyze prompt text"""
        words = prompt.lower().split()
        
        analysis = {
            'word_count': len(words),
            'character_count': len(prompt),
            'has_colors': any(color in prompt.lower() for color in 
                            ['red', 'blue', 'green', 'yellow', 'purple', 'orange', 'pink', 'black', 'white']),
            'has_style_words': any(style in prompt.lower() for style in 
                                 ['cartoon', 'realistic', 'abstract', 'vintage', 'modern', 'artistic']),
            'has_emotion_words': any(emotion in prompt.lower() for emotion in 
                                   ['happy', 'sad', 'angry', 'excited', 'calm', 'dramatic'])
        }
        
        return analysis
    
    def _validate_and_clean_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean metadata dictionary"""
        cleaned = {}
        
        for key, value in metadata.items():
            # Skip None values
            if value is None:
                continue
            
            # Convert datetime objects to ISO strings
            if isinstance(value, datetime):
                cleaned[key] = value.isoformat()
            # Ensure string keys and serializable values
            elif isinstance(key, str) and self._is_serializable(value):
                cleaned[key] = value
            else:
                logger.debug(f"Skipping non-serializable metadata: {key}={value}")
        
        return cleaned
    
    def _is_serializable(self, value: Any) -> bool:
        """Check if value is JSON serializable"""
        try:
            import json
            json.dumps(value)
            return True
        except (TypeError, ValueError):
            return False
    
    def extract_standard_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Extract only standard metadata fields"""
        standard = {}
        
        for field, expected_type in self.standard_fields.items():
            if field in metadata:
                value = metadata[field]
                # Basic type checking
                if isinstance(value, expected_type) or value is None:
                    standard[field] = value
                else:
                    logger.debug(f"Metadata field {field} has wrong type: expected {expected_type}, got {type(value)}")
        
        return standard


class MockupResultProcessor(MockupProcessorInterface):
    """
    Comprehensive processor for MockupResult objects - SOLID: Single Responsibility
    Combines image and metadata processing for complete result enhancement
    """
    
    def __init__(self, image_processor: MockupImageProcessor, metadata_processor: MockupMetadataProcessor):
        self.image_processor = image_processor
        self.metadata_processor = metadata_processor
    
    async def process(self, data: MockupResult) -> MockupResult:
        """Process complete mockup result"""
        if not isinstance(data, MockupResult):
            raise ValueError("MockupResultProcessor only processes MockupResult objects")
        
        try:
            # Process metadata first
            result = await self.metadata_processor.process(data)
            
            # Then process image if successful
            if result.success and result.image_bytes:
                result = await self.image_processor.process(result)
            
            # Add final processing timestamp
            result.metadata['final_processed_at'] = datetime.utcnow().isoformat()
            
            logger.debug(f"Completed full processing of result {result.job_id}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to process result {data.job_id}: {str(e)}")
            data.warnings.append(f"Result processing failed: {str(e)}")
            return data
    
    def can_process(self, data: Any) -> bool:
        """Check if processor can handle the data"""
        return isinstance(data, MockupResult)