"""
Mockup System Core Components - SOLID Principle Implementation
Core orchestration and execution logic following SOLID principles
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from .interfaces import (
    MockupOrchestratorInterface, MockupExecutorInterface, 
    MockupRegistryInterface, MockupValidatorInterface,
    MockupContextInterface
)
from .models import (
    MockupJob, MockupResult, MockupJobStatus, MockupSystemMetrics,
    MockupConfiguration, GeneratorMetrics
)
from .registry import MockupRegistry
from .validators import MockupValidator, MockupJobValidator
# MockupQueue is now handled by the unified job queue system

logger = logging.getLogger(__name__)


class MockupExecutor(MockupExecutorInterface):
    """
    Executes mockup generation jobs - SOLID: Single Responsibility
    Handles the actual execution of mockup generation with error handling and metrics
    """
    
    def __init__(self, registry: MockupRegistryInterface, validator: MockupValidatorInterface):
        self.registry = registry
        self.validator = validator
        self.metrics: Dict[str, GeneratorMetrics] = {}
    
    async def execute_mockup(self, job: MockupJob) -> MockupResult:
        """Execute a single mockup generation job"""
        start_time = datetime.utcnow()
        job.started_at = start_time
        job.status = MockupJobStatus.PROCESSING
        
        try:
            # Validate job
            validation_errors = self.validator.validate_job(job)
            if validation_errors:
                error_msg = f"Job validation failed: {', '.join(validation_errors)}"
                logger.error(f"Job {job.job_id} validation failed: {error_msg}")
                return MockupResult.failure_result(job.job_id, error_msg)
            
            # Get appropriate generator
            generator = None
            if job.generator_id:
                generator = self.registry.get_generator(job.generator_id)
            else:
                generator = self.registry.get_best_generator(job.context)
            
            if not generator:
                error_msg = "No suitable generator found for job"
                logger.error(f"Job {job.job_id}: {error_msg}")
                return MockupResult.failure_result(job.job_id, error_msg)
            
            # Execute generation
            logger.info(f"Executing job {job.job_id} with generator {generator.get_generator_id()}")
            result = await generator.generate_mockup(job.context)
            
            # Calculate processing time
            end_time = datetime.utcnow()
            processing_time = (end_time - start_time).total_seconds()
            
            # Update job status
            job.completed_at = end_time
            job.status = MockupJobStatus.COMPLETED if result.success else MockupJobStatus.FAILED
            
            # Update metrics
            self._update_generator_metrics(generator.get_generator_id(), result.success, processing_time)
            
            # Set processing time in result
            result.processing_time = processing_time
            
            logger.info(f"Job {job.job_id} completed in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            error_msg = f"Execution failed: {str(e)}"
            logger.error(f"Job {job.job_id} execution failed: {error_msg}", exc_info=True)
            
            job.completed_at = datetime.utcnow()
            job.status = MockupJobStatus.FAILED
            job.error_message = error_msg
            
            return MockupResult.failure_result(job.job_id, error_msg)
    
    async def execute_batch(self, jobs: List[MockupJob]) -> List[MockupResult]:
        """Execute multiple mockup jobs concurrently"""
        logger.info(f"Executing batch of {len(jobs)} jobs")
        
        # Execute all jobs concurrently
        tasks = [self.execute_mockup(job) for job in jobs]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                job_id = jobs[i].job_id
                error_msg = f"Batch execution error: {str(result)}"
                logger.error(f"Job {job_id} in batch failed: {error_msg}")
                processed_results.append(MockupResult.failure_result(job_id, error_msg))
            else:
                processed_results.append(result)
        
        return processed_results
    
    def _update_generator_metrics(self, generator_id: str, success: bool, processing_time: float):
        """Update metrics for a generator"""
        if generator_id not in self.metrics:
            self.metrics[generator_id] = GeneratorMetrics(generator_id=generator_id)
        
        metrics = self.metrics[generator_id]
        metrics.total_jobs += 1
        if success:
            metrics.successful_jobs += 1
        else:
            metrics.failed_jobs += 1
        
        # Update average processing time
        if metrics.total_jobs == 1:
            metrics.average_processing_time = processing_time
        else:
            # Running average
            metrics.average_processing_time = (
                (metrics.average_processing_time * (metrics.total_jobs - 1) + processing_time) 
                / metrics.total_jobs
            )
        
        metrics.last_used = datetime.utcnow()
    
    def get_generator_metrics(self, generator_id: str) -> Optional[GeneratorMetrics]:
        """Get metrics for a specific generator"""
        return self.metrics.get(generator_id)
    
    def get_all_metrics(self) -> Dict[str, GeneratorMetrics]:
        """Get all generator metrics"""
        return self.metrics.copy()


class MockupOrchestrator(MockupOrchestratorInterface):
    """
    Orchestrates the complete mockup generation process - SOLID: Single Responsibility
    Coordinates between registry, executor, queue, and validation components
    """
    
    def __init__(self, 
                 registry: MockupRegistryInterface,
                 executor: MockupExecutorInterface,
                 validator: MockupValidatorInterface,
                 config: MockupConfiguration):
        self.registry = registry
        self.executor = executor
        self.validator = validator
        self.config = config
        self.system_metrics = MockupSystemMetrics()
        self._start_time = datetime.utcnow()
        
        logger.info("MockupOrchestrator initialized with SOLID architecture")
    
    async def orchestrate_mockup(self, context: MockupContextInterface) -> MockupResult:
        """Orchestrate complete mockup generation process for single context"""
        try:
            # Validate context
            validation_errors = self.validator.validate_context(context)
            if validation_errors:
                error_msg = f"Context validation failed: {', '.join(validation_errors)}"
                logger.error(f"Context validation failed: {error_msg}")
                return MockupResult.failure_result("", error_msg)
            
            # Create job
            job = MockupJob.create(context)
            
            # Validate job
            job_errors = self.validator.validate_job(job)
            if job_errors:
                error_msg = f"Job validation failed: {', '.join(job_errors)}"
                logger.error(f"Job validation failed: {error_msg}")
                return MockupResult.failure_result(job.job_id, error_msg)
            
            # Execute directly (bypass queue for immediate execution)
            logger.info(f"Orchestrating mockup job {job.job_id}")
            result = await self.executor.execute_mockup(job)
            
            # Update system metrics
            self._update_system_metrics(result)
            
            return result
            
        except Exception as e:
            error_msg = f"Orchestration failed: {str(e)}"
            logger.error(f"Mockup orchestration failed: {error_msg}", exc_info=True)
            return MockupResult.failure_result("", error_msg)
    
    async def orchestrate_batch(self, contexts: List[MockupContextInterface]) -> List[MockupResult]:
        """Orchestrate batch mockup generation"""
        logger.info(f"Orchestrating batch of {len(contexts)} mockups")
        
        try:
            # Validate all contexts
            valid_contexts = []
            results = []
            
            for context in contexts:
                validation_errors = self.validator.validate_context(context)
                if validation_errors:
                    error_msg = f"Context validation failed: {', '.join(validation_errors)}"
                    results.append(MockupResult.failure_result("", error_msg))
                else:
                    valid_contexts.append(context)
            
            # Create jobs for valid contexts
            jobs = [MockupJob.create(context) for context in valid_contexts]
            
            # Execute batch
            batch_results = await self.executor.execute_batch(jobs)
            results.extend(batch_results)
            
            # Update system metrics
            for result in batch_results:
                self._update_system_metrics(result)
            
            return results
            
        except Exception as e:
            error_msg = f"Batch orchestration failed: {str(e)}"
            logger.error(f"Batch mockup orchestration failed: {error_msg}", exc_info=True)
            # Return failure results for all contexts
            return [MockupResult.failure_result("", error_msg) for _ in contexts]
    
    async def enqueue_mockup(self, context: MockupContextInterface) -> str:
        """Enqueue mockup for asynchronous processing"""
        try:
            # Validate context
            validation_errors = self.validator.validate_context(context)
            if validation_errors:
                raise ValueError(f"Context validation failed: {', '.join(validation_errors)}")
            
            # Create job
            job = MockupJob.create(context)
            
            # Note: Job queueing is now handled by the unified job queue system
            # This method is deprecated - use the unified queue manager instead
            raise NotImplementedError("Mockup job queueing is now handled by the unified job queue system")
            
        except Exception as e:
            logger.error(f"Failed to enqueue mockup: {str(e)}")
            raise
    
    async def get_job_result(self, job_id: str) -> Optional[MockupResult]:
        """Get result for a specific job - DEPRECATED"""
        # Job result retrieval is now handled by the unified job queue system
        raise NotImplementedError("Job result retrieval is now handled by the unified job queue system")
    
    def get_orchestration_metrics(self) -> Dict[str, Any]:
        """Get comprehensive orchestration metrics"""
        current_time = datetime.utcnow()
        uptime = (current_time - self._start_time).total_seconds()
        
        self.system_metrics.system_uptime = uptime
        self.system_metrics.last_updated = current_time
        self.system_metrics.active_generators = len(self.registry.get_all_generators())
        # Queue metrics are now handled by the unified job queue system
        self.system_metrics.jobs_in_queue = 0  # Placeholder - get from unified queue
        
        # Get executor metrics
        if hasattr(self.executor, 'get_all_metrics'):
            self.system_metrics.generator_metrics = self.executor.get_all_metrics()
        
        return {
            'system_metrics': self.system_metrics,
            'registry_info': self.registry.get_registry_info(),
            'queue_stats': {},  # Queue stats now handled by unified job queue system
            'configuration': self.config
        }
    
    def _update_system_metrics(self, result: MockupResult):
        """Update system-wide metrics"""
        self.system_metrics.total_jobs_processed += 1
        
        if result.processing_time:
            # Update average processing time
            if self.system_metrics.total_jobs_processed == 1:
                self.system_metrics.average_queue_time = result.processing_time
            else:
                # Running average
                total = self.system_metrics.total_jobs_processed
                current_avg = self.system_metrics.average_queue_time
                self.system_metrics.average_queue_time = (
                    (current_avg * (total - 1) + result.processing_time) / total
                )