"""
Mockup System Validators - SOLID Principle: Single Responsibility
Validation logic for mockup system components
"""

import logging
from typing import List, Any
from .interfaces import MockupValidatorInterface, MockupContextInterface
from .models import MockupJob, MockupResult, MockupCategory, AspectRatio

logger = logging.getLogger(__name__)


class MockupValidator(MockupValidatorInterface):
    """Main validator for mockup contexts, jobs, and results"""
    
    def __init__(self, min_image_size: int = 1024, max_image_size: int = 50 * 1024 * 1024):
        self.min_image_size = min_image_size  # 1KB minimum
        self.max_image_size = max_image_size  # 50MB maximum
    
    def validate_context(self, context: MockupContextInterface) -> List[str]:
        """Validate mockup context"""
        errors = []
        
        # Validate image data
        if not context.base_image_bytes:
            errors.append("Base image bytes are empty or None")
        elif len(context.base_image_bytes) < self.min_image_size:
            errors.append(f"Image size too small: {len(context.base_image_bytes)} bytes (minimum: {self.min_image_size})")
        elif len(context.base_image_bytes) > self.max_image_size:
            errors.append(f"Image size too large: {len(context.base_image_bytes)} bytes (maximum: {self.max_image_size})")
        
        # Validate prompt
        if not context.original_prompt or not context.original_prompt.strip():
            errors.append("Original prompt is empty or None")
        elif len(context.original_prompt.strip()) < 3:
            errors.append("Original prompt is too short (minimum 3 characters)")
        elif len(context.original_prompt) > 2000:
            errors.append("Original prompt is too long (maximum 2000 characters)")
        
        # Validate user info
        if not hasattr(context, 'user_info') or not context.user_info:
            errors.append("User info is missing")
        else:
            user_info = context.user_info
            if not hasattr(user_info, 'user_id') or user_info.user_id is None:
                errors.append("User ID is missing")
            elif not isinstance(user_info.user_id, int) or user_info.user_id <= 0:
                errors.append("User ID must be a positive integer")
            
            if not hasattr(user_info, 'user_name') or not user_info.user_name:
                errors.append("User name is missing")
            elif not isinstance(user_info.user_name, str) or len(user_info.user_name.strip()) < 1:
                errors.append("User name must be a non-empty string")
        
        # Validate category
        if not hasattr(context, 'category') or context.category is None:
            errors.append("Category is missing")
        elif not isinstance(context.category, MockupCategory):
            errors.append(f"Category must be a MockupCategory enum, got {type(context.category)}")
        
        # Validate aspect ratio
        if not hasattr(context, 'aspect_ratio') or context.aspect_ratio is None:
            errors.append("Aspect ratio is missing")
        elif not isinstance(context.aspect_ratio, AspectRatio):
            errors.append(f"Aspect ratio must be an AspectRatio enum, got {type(context.aspect_ratio)}")
        
        # Validate metadata
        if hasattr(context, 'metadata') and context.metadata is not None:
            if not isinstance(context.metadata, dict):
                errors.append("Metadata must be a dictionary")
        
        return errors
    
    def validate_job(self, job: MockupJob) -> List[str]:
        """Validate mockup job"""
        errors = []
        
        # Validate job ID
        if not job.job_id or not job.job_id.strip():
            errors.append("Job ID is empty or None")
        
        # Validate context
        if not job.context:
            errors.append("Job context is missing")
        else:
            # Validate the context using context validation
            context_errors = self.validate_context(job.context)
            errors.extend([f"Context validation: {error}" for error in context_errors])
        
        # Validate priority
        from .models import MockupJobPriority
        if not isinstance(job.priority, MockupJobPriority):
            errors.append(f"Priority must be a MockupJobPriority enum, got {type(job.priority)}")
        
        # Validate retry count
        if job.retry_count < 0:
            errors.append("Retry count cannot be negative")
        elif job.retry_count > job.max_retries:
            errors.append(f"Retry count ({job.retry_count}) exceeds max retries ({job.max_retries})")
        
        # Validate max retries
        if job.max_retries < 0:
            errors.append("Max retries cannot be negative")
        elif job.max_retries > 10:  # Reasonable upper limit
            errors.append("Max retries is too high (maximum: 10)")
        
        return errors
    
    def validate_result(self, result: MockupResult) -> List[str]:
        """Validate mockup result"""
        errors = []
        
        # Validate job ID
        if not result.job_id or not result.job_id.strip():
            errors.append("Result job ID is empty or None")
        
        # Validate success flag
        if not isinstance(result.success, bool):
            errors.append("Success flag must be a boolean")
        
        # Validate success-specific requirements
        if result.success:
            if not result.image_bytes and not result.image_url:
                errors.append("Successful result must have either image_bytes or image_url")
            
            if result.image_bytes and len(result.image_bytes) < self.min_image_size:
                errors.append(f"Result image size too small: {len(result.image_bytes)} bytes")
            
            if not result.generator_id:
                errors.append("Successful result must have generator_id")
        
        # Validate failure-specific requirements
        if not result.success:
            if not result.error_message:
                errors.append("Failed result must have error_message")
        
        # Validate processing time
        if result.processing_time is not None:
            if not isinstance(result.processing_time, (int, float)):
                errors.append("Processing time must be a number")
            elif result.processing_time < 0:
                errors.append("Processing time cannot be negative")
            elif result.processing_time > 3600:  # 1 hour max
                errors.append("Processing time is unreasonably high (maximum: 3600 seconds)")
        
        # Validate metadata
        if result.metadata is not None and not isinstance(result.metadata, dict):
            errors.append("Result metadata must be a dictionary")
        
        # Validate warnings
        if result.warnings is not None:
            if not isinstance(result.warnings, list):
                errors.append("Warnings must be a list")
            elif not all(isinstance(warning, str) for warning in result.warnings):
                errors.append("All warnings must be strings")
        
        return errors


class MockupJobValidator:
    """Specialized validator for job-specific validation logic"""
    
    def __init__(self, max_concurrent_jobs: int = 10):
        self.max_concurrent_jobs = max_concurrent_jobs
        self.active_jobs: set = set()
    
    def can_accept_job(self, job: MockupJob) -> tuple[bool, str]:
        """Check if system can accept a new job"""
        if len(self.active_jobs) >= self.max_concurrent_jobs:
            return False, f"Maximum concurrent jobs reached ({self.max_concurrent_jobs})"
        
        if job.job_id in self.active_jobs:
            return False, f"Job {job.job_id} is already active"
        
        return True, "Job can be accepted"
    
    def register_active_job(self, job_id: str):
        """Register a job as active"""
        self.active_jobs.add(job_id)
    
    def unregister_active_job(self, job_id: str):
        """Unregister a job as no longer active"""
        self.active_jobs.discard(job_id)
    
    def get_active_job_count(self) -> int:
        """Get number of currently active jobs"""
        return len(self.active_jobs)
    
    def validate_job_transition(self, job: MockupJob, new_status) -> List[str]:
        """Validate if job status transition is valid"""
        from .models import MockupJobStatus
        
        errors = []
        current_status = job.status
        
        # Define valid transitions
        valid_transitions = {
            MockupJobStatus.PENDING: [MockupJobStatus.PROCESSING, MockupJobStatus.CANCELLED],
            MockupJobStatus.PROCESSING: [MockupJobStatus.COMPLETED, MockupJobStatus.FAILED, MockupJobStatus.CANCELLED],
            MockupJobStatus.FAILED: [MockupJobStatus.RETRYING, MockupJobStatus.CANCELLED],
            MockupJobStatus.RETRYING: [MockupJobStatus.PROCESSING, MockupJobStatus.CANCELLED],
            MockupJobStatus.COMPLETED: [MockupJobStatus.CANCELLED],  # Only allow cancellation of completed jobs for cleanup
            MockupJobStatus.CANCELLED: []  # No transitions from cancelled
        }
        
        if current_status not in valid_transitions:
            errors.append(f"Unknown current status: {current_status}")
        elif new_status not in valid_transitions[current_status]:
            errors.append(f"Invalid status transition from {current_status} to {new_status}")
        
        return errors


class ImageValidator:
    """Validator specifically for image-related validation"""
    
    def __init__(self):
        self.supported_formats = {b'\xff\xd8\xff': 'JPEG', 
                                 b'\x89PNG\r\n\x1a\n': 'PNG',
                                 b'GIF87a': 'GIF',
                                 b'GIF89a': 'GIF',
                                 b'RIFF': 'WEBP'}
    
    def detect_image_format(self, image_bytes: bytes) -> str:
        """Detect image format from bytes"""
        for signature, format_name in self.supported_formats.items():
            if image_bytes.startswith(signature):
                return format_name
        return "UNKNOWN"
    
    def validate_image_format(self, image_bytes: bytes) -> List[str]:
        """Validate image format"""
        errors = []
        
        if len(image_bytes) < 8:
            errors.append("Image data too short to determine format")
            return errors
        
        format_name = self.detect_image_format(image_bytes)
        if format_name == "UNKNOWN":
            errors.append("Unsupported or unrecognized image format")
        
        return errors
    
    def validate_image_dimensions_from_bytes(self, image_bytes: bytes) -> List[str]:
        """Basic image dimension validation without external dependencies"""
        errors = []
        
        try:
            format_name = self.detect_image_format(image_bytes)
            
            if format_name == "PNG":
                # PNG dimension validation (basic)
                if len(image_bytes) >= 24:
                    width = int.from_bytes(image_bytes[16:20], 'big')
                    height = int.from_bytes(image_bytes[20:24], 'big')
                    
                    if width <= 0 or height <= 0:
                        errors.append("Invalid image dimensions")
                    elif width > 10000 or height > 10000:
                        errors.append("Image dimensions too large (max 10000x10000)")
                    elif width < 100 or height < 100:
                        errors.append("Image dimensions too small (min 100x100)")
            
            # Could add more format-specific validation here
            
        except Exception as e:
            errors.append(f"Error validating image dimensions: {str(e)}")
        
        return errors