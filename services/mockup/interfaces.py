"""
Mockup System Interfaces - SOLID Principle: Interface Segregation
Defines clear, focused interfaces for the mockup system components
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Protocol
from .models import MockupJob, MockupResult, MockupCategory, AspectRatio


class MockupContextInterface(Protocol):
    """Interface for mockup context objects"""
    
    @property
    def base_image_bytes(self) -> bytes:
        """Get base image data"""
        ...
    
    @property
    def original_prompt(self) -> str:
        """Get original prompt"""
        ...
    
    @property
    def user_info(self) -> Dict[str, Any]:
        """Get user information"""
        ...
    
    @property
    def aspect_ratio(self) -> AspectRatio:
        """Get aspect ratio"""
        ...
    
    @property
    def category(self) -> MockupCategory:
        """Get mockup category"""
        ...
    
    @property
    def metadata(self) -> Dict[str, Any]:
        """Get additional metadata"""
        ...


class MockupGeneratorInterface(ABC):
    """Interface for all mockup generators - SOLID: Single Responsibility"""
    
    @abstractmethod
    async def generate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Generate a mockup based on context"""
        pass
    
    @abstractmethod
    def get_generator_id(self) -> str:
        """Get unique generator identifier"""
        pass
    
    @abstractmethod
    def get_display_name(self) -> str:
        """Get human-readable display name"""
        pass
    
    @abstractmethod
    def get_supported_categories(self) -> List[MockupCategory]:
        """Get supported product categories"""
        pass
    
    @abstractmethod
    def get_supported_aspect_ratios(self) -> List[AspectRatio]:
        """Get supported aspect ratios"""
        pass
    
    @abstractmethod
    def get_priority(self) -> int:
        """Get generation priority (lower = higher priority)"""
        pass
    
    @abstractmethod
    def can_handle(self, context: MockupContextInterface) -> bool:
        """Check if generator can handle the context"""
        pass


class MockupRegistryInterface(ABC):
    """Interface for mockup registry - SOLID: Dependency Inversion"""
    
    @abstractmethod
    def register_generator(self, generator: MockupGeneratorInterface) -> None:
        """Register a mockup generator"""
        pass
    
    @abstractmethod
    def unregister_generator(self, generator_id: str) -> None:
        """Unregister a mockup generator"""
        pass
    
    @abstractmethod
    def get_generator(self, generator_id: str) -> Optional[MockupGeneratorInterface]:
        """Get generator by ID"""
        pass
    
    @abstractmethod
    def get_generators_for_category(self, category: MockupCategory) -> List[MockupGeneratorInterface]:
        """Get generators for specific category"""
        pass
    
    @abstractmethod
    def get_best_generator(self, context: MockupContextInterface) -> Optional[MockupGeneratorInterface]:
        """Get best generator for context"""
        pass


class MockupExecutorInterface(ABC):
    """Interface for mockup execution - SOLID: Single Responsibility"""
    
    @abstractmethod
    async def execute_mockup(self, job: MockupJob) -> MockupResult:
        """Execute a mockup generation job"""
        pass
    
    @abstractmethod
    async def execute_batch(self, jobs: List[MockupJob]) -> List[MockupResult]:
        """Execute multiple mockup jobs"""
        pass


class MockupQueueInterface(ABC):
    """Interface for mockup job queue - SOLID: Single Responsibility"""
    
    @abstractmethod
    async def enqueue_job(self, job: MockupJob) -> str:
        """Enqueue a mockup job and return job ID"""
        pass
    
    @abstractmethod
    async def dequeue_job(self) -> Optional[MockupJob]:
        """Dequeue next job"""
        pass
    
    @abstractmethod
    async def get_job_status(self, job_id: str) -> Optional[str]:
        """Get job status"""
        pass
    
    @abstractmethod
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a job"""
        pass


class MockupValidatorInterface(ABC):
    """Interface for mockup validation - SOLID: Single Responsibility"""
    
    @abstractmethod
    def validate_context(self, context: MockupContextInterface) -> List[str]:
        """Validate mockup context, return list of errors"""
        pass
    
    @abstractmethod
    def validate_job(self, job: MockupJob) -> List[str]:
        """Validate mockup job, return list of errors"""
        pass
    
    @abstractmethod
    def validate_result(self, result: MockupResult) -> List[str]:
        """Validate mockup result, return list of errors"""
        pass


class MockupProcessorInterface(ABC):
    """Interface for mockup processors - SOLID: Single Responsibility"""
    
    @abstractmethod
    async def process(self, data: Any) -> Any:
        """Process data"""
        pass
    
    @abstractmethod
    def can_process(self, data: Any) -> bool:
        """Check if processor can handle data"""
        pass


class MockupStrategyInterface(ABC):
    """Interface for mockup strategies - SOLID: Open/Closed Principle"""
    
    @abstractmethod
    async def execute_strategy(self, context: MockupContextInterface) -> MockupResult:
        """Execute mockup strategy"""
        pass
    
    @abstractmethod
    def get_strategy_name(self) -> str:
        """Get strategy name"""
        pass
    
    @abstractmethod
    def is_applicable(self, context: MockupContextInterface) -> bool:
        """Check if strategy is applicable"""
        pass


class MockupFactoryInterface(ABC):
    """Interface for mockup factories - SOLID: Single Responsibility"""
    
    @abstractmethod
    def create(self, **kwargs) -> Any:
        """Create object based on parameters"""
        pass
    
    @abstractmethod
    def can_create(self, **kwargs) -> bool:
        """Check if factory can create object with given parameters"""
        pass


class MockupOrchestratorInterface(ABC):
    """Interface for mockup orchestration - SOLID: Single Responsibility"""
    
    @abstractmethod
    async def orchestrate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Orchestrate complete mockup generation process"""
        pass
    
    @abstractmethod
    async def orchestrate_batch(self, contexts: List[MockupContextInterface]) -> List[MockupResult]:
        """Orchestrate batch mockup generation"""
        pass
    
    @abstractmethod
    def get_orchestration_metrics(self) -> Dict[str, Any]:
        """Get orchestration metrics"""
        pass