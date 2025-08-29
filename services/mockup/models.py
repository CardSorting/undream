"""
Mockup System Models - Data Models and Enums
Centralized data structures for the mockup system
"""

import uuid
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime


class MockupCategory(Enum):
    """Product categories for mockup generation"""
    PLAYMAT = "playmat"
    ATC = "atc"
    POSTER = "poster"
    CANVAS = "canvas"
    SHIRT = "shirt"
    PINBACK_BUTTON = "pinback_button"
    SWEATSHIRT = "sweatshirt"
    PHONE_CASE = "phone_case"
    NOTEBOOK = "notebook"
    MUG = "mug"
    HOODIE = "hoodie"
    BUSINESS_CARD = "business_card"
    INSTANT_FILM = "instant_film"
    MAGNET = "magnet"
    TOTE_BAG = "tote_bag"
    COASTERS = "coasters"
    GENERAL = "general"


class AspectRatio(Enum):
    """Supported aspect ratios for mockup generation"""
    RATIO_16_9 = "16:9"  # Playmats, posters
    RATIO_9_16 = "9:16"  # ATCs, phone wallpapers
    RATIO_1_1 = "1:1"    # Instagram posts, stickers
    RATIO_21_9 = "21:9"  # Ultrawide monitors
    RATIO_4_3 = "4:3"    # Standard prints
    RATIO_3_4 = "3:4"    # Portrait standard prints


class MockupJobStatus(Enum):
    """Status of mockup generation jobs"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


class MockupJobPriority(Enum):
    """Priority levels for mockup jobs"""
    LOW = 10
    NORMAL = 5
    HIGH = 1
    URGENT = 0


@dataclass
class UserInfo:
    """User information for mockup generation"""
    user_id: int
    user_name: str
    additional_info: Optional[Dict[str, Any]] = None


@dataclass
class MockupContext:
    """Context object containing all information needed for mockup generation"""
    base_image_bytes: bytes
    original_prompt: str
    user_info: UserInfo
    aspect_ratio: AspectRatio
    category: MockupCategory
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def user_id(self) -> int:
        """Get user ID"""
        return self.user_info.user_id
    
    @property
    def user_name(self) -> str:
        """Get user name"""
        return self.user_info.user_name


@dataclass
class MockupJob:
    """Mockup generation job"""
    job_id: str
    context: MockupContext
    generator_id: Optional[str] = None
    priority: MockupJobPriority = MockupJobPriority.NORMAL
    status: MockupJobStatus = MockupJobStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int = 0
    max_retries: int = 3
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def create(cls, context: MockupContext, priority: MockupJobPriority = MockupJobPriority.NORMAL) -> 'MockupJob':
        """Create a new mockup job"""
        return cls(
            job_id=str(uuid.uuid4()),
            context=context,
            priority=priority
        )
    
    @property
    def is_retryable(self) -> bool:
        """Check if job can be retried"""
        return self.retry_count < self.max_retries and self.status == MockupJobStatus.FAILED
    
    @property
    def processing_time(self) -> Optional[float]:
        """Get processing time in seconds"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None


@dataclass
class MockupResult:
    """Result of mockup generation"""
    job_id: str
    success: bool
    image_bytes: Optional[bytes] = None
    image_url: Optional[str] = None
    generator_id: Optional[str] = None
    processing_time: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    @classmethod
    def success_result(cls, job_id: str, image_bytes: bytes, generator_id: str, 
                      processing_time: Optional[float] = None, **kwargs) -> 'MockupResult':
        """Create a successful result"""
        return cls(
            job_id=job_id,
            success=True,
            image_bytes=image_bytes,
            generator_id=generator_id,
            processing_time=processing_time,
            **kwargs
        )
    
    @classmethod
    def failure_result(cls, job_id: str, error_message: str, 
                      generator_id: Optional[str] = None, **kwargs) -> 'MockupResult':
        """Create a failure result"""
        return cls(
            job_id=job_id,
            success=False,
            error_message=error_message,
            generator_id=generator_id,
            **kwargs
        )


@dataclass
class GeneratorMetrics:
    """Metrics for a mockup generator"""
    generator_id: str
    total_jobs: int = 0
    successful_jobs: int = 0
    failed_jobs: int = 0
    average_processing_time: float = 0.0
    last_used: Optional[datetime] = None
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate"""
        if self.total_jobs == 0:
            return 0.0
        return self.successful_jobs / self.total_jobs
    
    @property
    def failure_rate(self) -> float:
        """Calculate failure rate"""
        return 1.0 - self.success_rate


@dataclass
class MockupSystemMetrics:
    """Overall system metrics"""
    total_jobs_processed: int = 0
    jobs_in_queue: int = 0
    active_generators: int = 0
    average_queue_time: float = 0.0
    system_uptime: float = 0.0
    last_updated: datetime = field(default_factory=datetime.utcnow)
    generator_metrics: Dict[str, GeneratorMetrics] = field(default_factory=dict)


@dataclass
class MockupConfiguration:
    """Configuration for mockup system"""
    max_concurrent_jobs: int = 3
    job_timeout_seconds: int = 300
    max_retries: int = 3
    retry_delay_seconds: int = 5
    cleanup_completed_jobs_after_hours: int = 24
    enable_metrics: bool = True
    enable_job_persistence: bool = False
    queue_size_limit: int = 1000