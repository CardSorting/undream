"""
Unified Job Queue System - Single queue to replace all existing queue systems
Prevents circular loops and provides centralized job processing for the API
"""

import asyncio
import logging
import time
import hashlib
import uuid
from typing import Dict, List, Optional, Any, Callable, Union
from datetime import datetime, timedelta
from collections import defaultdict, deque
from dataclasses import dataclass, field
from enum import Enum
import json

logger = logging.getLogger(__name__)


class JobType(Enum):
    """Types of jobs the unified queue can handle"""
    IMAGE_GENERATION = "image_generation"
    IMAGE_EDITING = "image_editing"
    MOCKUP_CREATION = "mockup_creation"
    STICKER_CREATION = "sticker_creation"
    WORDPRESS_UPLOAD = "wordpress_upload"
    WOOCOMMERCE_SYNC = "woocommerce_sync"
    SEO_OPTIMIZATION = "seo_optimization"


class JobPriority(Enum):
    """Job priority levels"""
    LOW = 3
    NORMAL = 2
    HIGH = 1
    URGENT = 0


class JobStatus(Enum):
    """Job status states"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


@dataclass
class UnifiedJob:
    """Unified job data structure for all job types"""
    job_id: str
    job_type: JobType
    user_id: int
    user_name: str
    priority: JobPriority = JobPriority.NORMAL
    status: JobStatus = JobStatus.PENDING
    
    # Job data
    input_data: Dict[str, Any] = field(default_factory=dict)
    output_data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Timing
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Error handling
    retry_count: int = 0
    max_retries: int = 3
    error_message: Optional[str] = None
    
    # Dependencies - prevents circular loops
    depends_on: List[str] = field(default_factory=list)  # Job IDs this job depends on
    blocks: List[str] = field(default_factory=list)  # Job IDs blocked by this job
    
    def get_processing_time(self) -> Optional[float]:
        """Get job processing time in seconds"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    def get_wait_time(self) -> float:
        """Get time job waited in queue"""
        start_time = self.started_at or datetime.utcnow()
        return (start_time - self.created_at).total_seconds()
    
    def is_retryable(self) -> bool:
        """Check if job can be retried"""
        return self.retry_count < self.max_retries and self.job_type != JobType.IMAGE_GENERATION
    
    def get_dedup_hash(self) -> str:
        """Generate hash for deduplication"""
        # Create hash based on job type, user, and key input data
        key_data = {
            'job_type': self.job_type.value,
            'user_id': self.user_id,
            'input_subset': {}
        }
        
        # Include specific input data for deduplication
        if self.job_type == JobType.IMAGE_GENERATION:
            key_data['input_subset'] = {
                'prompt': self.input_data.get('prompt', ''),
                'aspect_ratio': self.input_data.get('aspect_ratio', '1:1')
            }
        elif self.job_type == JobType.MOCKUP_CREATION:
            image_bytes = self.input_data.get('base_image_bytes', b'')
            if image_bytes:
                key_data['input_subset']['image_hash'] = hashlib.md5(image_bytes).hexdigest()
            key_data['input_subset']['product_category'] = self.input_data.get('product_category', '')
        elif self.job_type == JobType.WORDPRESS_UPLOAD:
            image_bytes = self.input_data.get('image_bytes', b'')
            if image_bytes:
                key_data['input_subset']['image_hash'] = hashlib.md5(image_bytes).hexdigest()
        
        hash_string = json.dumps(key_data, sort_keys=True)
        return hashlib.sha256(hash_string.encode()).hexdigest()[:16]
    
    def get_resource_hash(self) -> Optional[str]:
        """Generate hash for resource locking to prevent collisions"""
        if self.job_type == JobType.MOCKUP_CREATION:
            # Lock based on base image to ensure sequential processing (API doesn't support concurrent requests)
            image_bytes = self.input_data.get('base_image_bytes', b'')
            if image_bytes:
                return hashlib.md5(image_bytes).hexdigest()[:16]
        elif self.job_type == JobType.IMAGE_EDITING:
            # Lock based on processed images to prevent concurrent editing
            processed_images = self.input_data.get('processed_images', [])
            if processed_images:
                image_data = str(processed_images[0]).encode() if processed_images else b''
                return hashlib.md5(image_data).hexdigest()[:16]
        
        return None


class UnifiedJobQueue:
    """
    Unified job queue system that replaces all existing queues
    Prevents circular loops through centralized job management and dependency tracking
    """
    
    def __init__(self, 
                 max_concurrent_jobs: int = 5,
                 max_queue_size: int = 200,
                 cleanup_interval_minutes: int = 30,
                 job_ttl_hours: int = 24):
        
        self.max_concurrent_jobs = max_concurrent_jobs
        self.max_queue_size = max_queue_size
        self.cleanup_interval_minutes = cleanup_interval_minutes
        self.job_ttl_hours = job_ttl_hours
        
        # Job storage
        self._jobs: Dict[str, UnifiedJob] = {}  # All jobs
        self._pending_queue: deque = deque()  # Priority queue of job_ids
        self._processing: Dict[str, UnifiedJob] = {}  # Currently processing
        self._completed: Dict[str, UnifiedJob] = {}  # Completed jobs cache
        
        # Deduplication
        self._job_hashes: Dict[str, str] = {}  # hash -> job_id mapping
        
        # Worker management
        self._workers: List[asyncio.Task] = []
        self._running = False
        self._cleanup_task: Optional[asyncio.Task] = None
        
        # Job processors - registered by job type
        self._processors: Dict[JobType, Callable] = {}
        
        # Statistics
        self._stats = {
            'total_jobs_created': 0,
            'total_jobs_completed': 0,
            'total_jobs_failed': 0,
            'total_jobs_deduplicated': 0,
            'average_processing_time': 0.0,
            'average_wait_time': 0.0
        }
        
        # Thread safety
        self._lock = asyncio.Lock()
        
        # Resource locking for collision prevention
        self._resource_locks: Dict[str, asyncio.Lock] = {}  # resource_hash -> lock
        self._active_resources: Dict[str, str] = {}  # resource_hash -> job_id
        
        logger.info(f"Unified job queue initialized: max_concurrent={max_concurrent_jobs}, max_queue_size={max_queue_size}")
    
    def register_processor(self, job_type: JobType, processor: Callable):
        """Register a processor function for a job type"""
        self._processors[job_type] = processor
        logger.info(f"Registered processor for {job_type.value}")
    
    async def start(self):
        """Start the queue system"""
        if self._running:
            logger.warning("Queue system already running")
            return
        
        self._running = True
        
        # Start worker tasks
        for i in range(self.max_concurrent_jobs):
            worker_id = f"unified_worker_{i}"
            task = asyncio.create_task(self._worker_loop(worker_id))
            self._workers.append(task)
        
        # Start cleanup task
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        
        logger.info(f"Unified queue started with {self.max_concurrent_jobs} workers")
    
    async def stop(self):
        """Stop the queue system"""
        if not self._running:
            return
        
        self._running = False
        
        # Cancel cleanup task
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        
        # Cancel workers
        for worker in self._workers:
            worker.cancel()
        
        # Wait for workers to complete
        if self._workers:
            await asyncio.gather(*self._workers, return_exceptions=True)
        
        self._workers.clear()
        logger.info("Unified queue stopped")
    
    async def submit_job(self, 
                        job_type: JobType,
                        user_id: int,
                        user_name: str,
                        input_data: Dict[str, Any],
                        priority: JobPriority = JobPriority.NORMAL,
                        metadata: Optional[Dict[str, Any]] = None,
                        depends_on: Optional[List[str]] = None) -> str:
        """
        Submit a job to the unified queue
        
        Args:
            job_type: Type of job to process
                    user_id: User ID
        user_name: User name
            input_data: Job input data
            priority: Job priority level
            metadata: Additional metadata
            depends_on: List of job IDs this job depends on
            
        Returns:
            Job ID for tracking
            
        Raises:
            ValueError: If queue is full or job is duplicate
            RuntimeError: If dependencies are circular
        """
        async with self._lock:
            # Check queue capacity
            if len(self._jobs) >= self.max_queue_size:
                raise ValueError(f"Queue at capacity ({len(self._jobs)}/{self.max_queue_size})")
            
            # Create job
            job_id = f"{job_type.value}_{user_id}_{uuid.uuid4().hex[:8]}"
            job = UnifiedJob(
                job_id=job_id,
                job_type=job_type,
                user_id=user_id,
                user_name=user_name,
                priority=priority,
                input_data=input_data,
                metadata=metadata or {},
                depends_on=depends_on or []
            )
            
            # Check for duplicates
            dedup_hash = job.get_dedup_hash()
            if dedup_hash in self._job_hashes:
                existing_job_id = self._job_hashes[dedup_hash]
                existing_job = self._jobs.get(existing_job_id)
                if existing_job and existing_job.status in [JobStatus.PENDING, JobStatus.PROCESSING]:
                    self._stats['total_jobs_deduplicated'] += 1
                    logger.info(f"Duplicate job detected, returning existing: {existing_job_id}")
                    return existing_job_id
            
            # Check for circular dependencies
            if self._has_circular_dependency(job_id, job.depends_on):
                raise RuntimeError(f"Circular dependency detected for job {job_id}")
            
            # Store job
            self._jobs[job_id] = job
            self._job_hashes[dedup_hash] = job_id
            
            # Add to queue if dependencies are satisfied
            if self._are_dependencies_satisfied(job):
                self._add_to_pending_queue(job)
            
            self._stats['total_jobs_created'] += 1
            
            logger.info(f"Submitted {job_type.value} job: {job_id} (priority: {priority.name})")
            return job_id
    
    async def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job status and information"""
        job = self._jobs.get(job_id)
        if not job:
            return None
        
        return {
            'job_id': job.job_id,
            'job_type': job.job_type.value,
            'status': job.status.value,
            'priority': job.priority.name,
            'user_id': job.user_id,
            'created_at': job.created_at.isoformat(),
            'started_at': job.started_at.isoformat() if job.started_at else None,
            'completed_at': job.completed_at.isoformat() if job.completed_at else None,
            'processing_time': job.get_processing_time(),
            'wait_time': job.get_wait_time(),
            'retry_count': job.retry_count,
            'error_message': job.error_message,
            'depends_on': job.depends_on,
            'metadata': job.metadata
        }
    
    async def get_job_result(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job result data"""
        job = self._jobs.get(job_id)
        if not job or job.status != JobStatus.COMPLETED:
            return None
        
        return job.output_data
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a job"""
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return False
            
            if job.status == JobStatus.PROCESSING:
                # Can't cancel processing jobs immediately
                job.status = JobStatus.CANCELLED
                logger.warning(f"Job {job_id} marked for cancellation but still processing")
                return False
            
            if job.status == JobStatus.PENDING:
                job.status = JobStatus.CANCELLED
                job.completed_at = datetime.utcnow()
                
                # Remove from pending queue
                try:
                    self._pending_queue.remove(job_id)
                except ValueError:
                    pass  # Not in queue
                
                logger.info(f"Cancelled job {job_id}")
                return True
            
            return False
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get comprehensive queue statistics"""
        # Calculate job type distribution
        job_type_counts = defaultdict(int)
        status_counts = defaultdict(int)
        
        for job in self._jobs.values():
            job_type_counts[job.job_type.value] += 1
            status_counts[job.status.value] += 1
        
        return {
            **self._stats,
            'queue_size': len(self._pending_queue),
            'processing_count': len(self._processing),
            'total_jobs': len(self._jobs),
            'completed_cached': len(self._completed),
            'job_type_distribution': dict(job_type_counts),
            'status_distribution': dict(status_counts),
            'registered_processors': [jt.value for jt in self._processors.keys()],
            'running': self._running,
            'workers_active': len([w for w in self._workers if not w.done()])
        }
    
    async def _worker_loop(self, worker_id: str):
        """Main worker loop"""
        logger.info(f"Worker {worker_id} started")
        
        try:
            while self._running:
                try:
                    # Get next job
                    job = await self._get_next_job()
                    
                    if job:
                        await self._process_job(job, worker_id)
                    else:
                        # No work available
                        await asyncio.sleep(0.1)
                        
                except Exception as e:
                    logger.error(f"Error in worker {worker_id}: {e}", exc_info=True)
                    await asyncio.sleep(1)
                    
        except asyncio.CancelledError:
            logger.info(f"Worker {worker_id} cancelled")
            raise
        except Exception as e:
            logger.error(f"Fatal error in worker {worker_id}: {e}", exc_info=True)
        finally:
            logger.info(f"Worker {worker_id} ended")
    
    async def _get_next_job(self) -> Optional[UnifiedJob]:
        """Get next job from queue"""
        async with self._lock:
            if not self._pending_queue:
                return None
            
            # Find highest priority job with satisfied dependencies
            for i, job_id in enumerate(self._pending_queue):
                job = self._jobs.get(job_id)
                if not job or job.status != JobStatus.PENDING:
                    # Remove invalid job
                    del self._pending_queue[i]
                    continue
                
                # Check if dependencies are satisfied
                if self._are_dependencies_satisfied(job):
                    # Remove from queue and start processing
                    del self._pending_queue[i]
                    job.status = JobStatus.PROCESSING
                    job.started_at = datetime.utcnow()
                    self._processing[job_id] = job
                    return job
            
            return None
    
    async def _process_job(self, job: UnifiedJob, worker_id: str):
        """Process a single job with resource locking"""
        logger.info(f"Worker {worker_id} processing {job.job_type.value} job: {job.job_id}")
        
        # Check if job needs resource locking
        resource_hash = job.get_resource_hash()
        resource_lock = None
        
        if resource_hash:
            # Acquire resource lock to prevent collisions
            async with self._lock:
                if resource_hash not in self._resource_locks:
                    self._resource_locks[resource_hash] = asyncio.Lock()
                resource_lock = self._resource_locks[resource_hash]
                
                # Check if resource is already in use
                if resource_hash in self._active_resources:
                    active_job = self._active_resources[resource_hash]
                    logger.info(f"Job {job.job_id} waiting for resource {resource_hash} (used by {active_job})")
            
            # Acquire the resource lock
            await resource_lock.acquire()
            
            # Mark resource as active
            async with self._lock:
                self._active_resources[resource_hash] = job.job_id
            
            logger.info(f"Job {job.job_id} acquired resource lock {resource_hash}")
        
        try:
            # Get processor for job type
            processor = self._processors.get(job.job_type)
            if not processor:
                raise ValueError(f"No processor registered for job type: {job.job_type.value}")
            
            # Process the job
            start_time = time.time()
            result = await processor(job.input_data, job.metadata)
            processing_time = time.time() - start_time
            
            # Mark as completed
            async with self._lock:
                job.status = JobStatus.COMPLETED
                job.completed_at = datetime.utcnow()
                job.output_data = result if isinstance(result, dict) else {'result': result}
                
                # Remove from processing
                if job.job_id in self._processing:
                    del self._processing[job.job_id]
                
                # Move to completed cache
                self._completed[job.job_id] = job
                
                # Update statistics
                self._stats['total_jobs_completed'] += 1
                self._update_average_processing_time(processing_time)
                
                # Check for jobs that were waiting for this one
                await self._check_dependent_jobs(job.job_id)
            
            logger.info(f"Worker {worker_id} completed job {job.job_id} in {processing_time:.2f}s")
            
        except Exception as e:
            # Handle job failure
            async with self._lock:
                await self._handle_job_failure(job, str(e), worker_id)
        finally:
            # Always release resource lock
            if resource_hash and resource_lock:
                async with self._lock:
                    # Remove from active resources
                    if resource_hash in self._active_resources and self._active_resources[resource_hash] == job.job_id:
                        del self._active_resources[resource_hash]
                
                resource_lock.release()
                logger.info(f"Job {job.job_id} released resource lock {resource_hash}")
    
    async def _handle_job_failure(self, job: UnifiedJob, error: str, worker_id: str):
        """Handle job failure with retry logic"""
        job.error_message = error
        job.retry_count += 1
        
        # Remove from processing
        if job.job_id in self._processing:
            del self._processing[job.job_id]
        
        if job.is_retryable():
            # Retry with exponential backoff
            retry_delay = min(2 ** job.retry_count, 60)  # Max 1 minute delay
            job.status = JobStatus.RETRYING
            
            logger.warning(f"Job {job.job_id} failed, retrying in {retry_delay}s: {error}")
            
            # Schedule retry
            asyncio.create_task(self._schedule_retry(job, retry_delay))
        else:
            # Permanent failure
            job.status = JobStatus.FAILED
            job.completed_at = datetime.utcnow()
            self._stats['total_jobs_failed'] += 1
            
            logger.error(f"Job {job.job_id} failed permanently: {error}")
    
    async def _schedule_retry(self, job: UnifiedJob, delay: float):
        """Schedule a job retry after delay"""
        await asyncio.sleep(delay)
        
        async with self._lock:
            if job.status == JobStatus.RETRYING and self._running:
                job.status = JobStatus.PENDING
                self._add_to_pending_queue(job)
    
    def _are_dependencies_satisfied(self, job: UnifiedJob) -> bool:
        """Check if all job dependencies are satisfied"""
        for dep_job_id in job.depends_on:
            dep_job = self._jobs.get(dep_job_id)
            if not dep_job or dep_job.status != JobStatus.COMPLETED:
                return False
        return True
    
    async def _check_dependent_jobs(self, completed_job_id: str):
        """Check for jobs that were waiting for this job to complete"""
        jobs_to_queue = []
        
        for job in self._jobs.values():
            if (job.status == JobStatus.PENDING and 
                completed_job_id in job.depends_on and 
                self._are_dependencies_satisfied(job)):
                jobs_to_queue.append(job)
        
        for job in jobs_to_queue:
            self._add_to_pending_queue(job)
    
    def _add_to_pending_queue(self, job: UnifiedJob):
        """Add job to pending queue with priority ordering"""
        # Insert based on priority (lower value = higher priority)
        inserted = False
        for i, existing_job_id in enumerate(self._pending_queue):
            existing_job = self._jobs.get(existing_job_id)
            if existing_job and existing_job.priority.value > job.priority.value:
                self._pending_queue.insert(i, job.job_id)
                inserted = True
                break
        
        if not inserted:
            self._pending_queue.append(job.job_id)
    
    def _has_circular_dependency(self, job_id: str, depends_on: List[str]) -> bool:
        """Check for circular dependencies"""
        visited = set()
        
        def check_circular(current_deps: List[str]) -> bool:
            for dep_id in current_deps:
                if dep_id == job_id:
                    return True
                if dep_id in visited:
                    continue
                visited.add(dep_id)
                
                dep_job = self._jobs.get(dep_id)
                if dep_job and check_circular(dep_job.depends_on):
                    return True
            return False
        
        return check_circular(depends_on)
    
    def _update_average_processing_time(self, processing_time: float):
        """Update rolling average processing time"""
        total_completed = self._stats['total_jobs_completed']
        current_avg = self._stats['average_processing_time']
        
        self._stats['average_processing_time'] = (
            (current_avg * (total_completed - 1) + processing_time) / total_completed
        )
    
    async def _cleanup_loop(self):
        """Cleanup old completed jobs"""
        logger.info("Cleanup loop started")
        
        try:
            while self._running:
                await asyncio.sleep(self.cleanup_interval_minutes * 60)
                await self._cleanup_old_jobs()
        except asyncio.CancelledError:
            logger.info("Cleanup loop cancelled")
            raise
        except Exception as e:
            logger.error(f"Error in cleanup loop: {e}", exc_info=True)
        finally:
            logger.info("Cleanup loop ended")
    
    async def _cleanup_old_jobs(self):
        """Clean up old completed/failed jobs"""
        cutoff_time = datetime.utcnow() - timedelta(hours=self.job_ttl_hours)
        
        jobs_to_remove = []
        for job_id, job in self._jobs.items():
            if (job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED] and
                job.completed_at and job.completed_at < cutoff_time):
                jobs_to_remove.append(job_id)
        
        # Remove old jobs
        for job_id in jobs_to_remove:
            job = self._jobs[job_id]
            dedup_hash = job.get_dedup_hash()
            resource_hash = job.get_resource_hash()
            
            del self._jobs[job_id]
            if dedup_hash in self._job_hashes and self._job_hashes[dedup_hash] == job_id:
                del self._job_hashes[dedup_hash]
            if job_id in self._completed:
                del self._completed[job_id]
            
            # Clean up resource locks if no longer needed
            if resource_hash and resource_hash in self._active_resources:
                if self._active_resources[resource_hash] == job_id:
                    del self._active_resources[resource_hash]
                    
            # Clean up unused resource locks
            if resource_hash and resource_hash in self._resource_locks:
                # Check if any remaining jobs use this resource
                resource_in_use = any(
                    j.get_resource_hash() == resource_hash 
                    for j in self._jobs.values()
                )
                if not resource_in_use:
                    del self._resource_locks[resource_hash]
        
        if jobs_to_remove:
            logger.info(f"Cleaned up {len(jobs_to_remove)} old jobs")


# Global unified queue instance
_global_queue: Optional[UnifiedJobQueue] = None


async def get_unified_queue() -> UnifiedJobQueue:
    """Get or create the global unified queue instance"""
    global _global_queue
    
    if _global_queue is None:
        _global_queue = UnifiedJobQueue()
        await _global_queue.start()
    
    return _global_queue