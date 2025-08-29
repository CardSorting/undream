"""
Job Flow Controller - Prevents queue loops and manages job dependencies
Single Responsibility: Enforce one-way job flow and prevent circular processing
"""

import logging
import time
import hashlib
from enum import Enum
from typing import Dict, Set, Optional, Any, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class JobType(Enum):
    """Types of jobs in the system"""
    IMAGE_GENERATION = "image_generation"
    MOCKUP_GENERATION = "mockup_generation"
    WOOCOMMERCE_SYNC = "woocommerce_sync"
    SEO_OPTIMIZATION = "seo_optimization"
    WORDPRESS_UPLOAD = "wordpress_upload"


class JobState(Enum):
    """Job processing states - enforces forward-only progression"""
    CREATED = "created"
    MOCKUP_GENERATED = "mockup_generated"
    SYNCED_TO_WOOCOMMERCE = "synced_to_woocommerce"
    SEO_ENHANCED = "seo_enhanced"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class JobLineage:
    """Tracks the lineage and state of a job to prevent loops"""
    image_hash: str
    user_id: int
    current_state: JobState
    processed_types: Set[JobType] = field(default_factory=set)
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_update: datetime = field(default_factory=datetime.utcnow)
    retry_counts: Dict[JobType, int] = field(default_factory=dict)
    max_retries: int = 2
    
    def can_process(self, job_type: JobType) -> bool:
        """Check if this job type can be processed for this lineage"""
        # Check if already processed this type too many times
        current_retries = self.retry_counts.get(job_type, 0)
        if current_retries >= self.max_retries:
            return False
        
        # Check state progression rules
        return self._check_state_progression(job_type)
    
    def _check_state_progression(self, job_type: JobType) -> bool:
        """Enforce proper job state progression"""
        # Define allowed progressions
        allowed_progressions = {
            JobState.CREATED: [JobType.IMAGE_GENERATION, JobType.MOCKUP_GENERATION],
            JobState.MOCKUP_GENERATED: [JobType.WOOCOMMERCE_SYNC, JobType.WORDPRESS_UPLOAD],
            JobState.SYNCED_TO_WOOCOMMERCE: [JobType.SEO_OPTIMIZATION, JobType.WORDPRESS_UPLOAD],
            JobState.SEO_ENHANCED: [],  # Terminal state
            JobState.COMPLETED: [],     # Terminal state
            JobState.FAILED: []         # Terminal state
        }
        
        return job_type in allowed_progressions.get(self.current_state, [])
    
    def advance_state(self, job_type: JobType, success: bool = True):
        """Advance the job state based on completed job type"""
        self.processed_types.add(job_type)
        self.last_update = datetime.utcnow()
        
        # Increment retry count
        self.retry_counts[job_type] = self.retry_counts.get(job_type, 0) + 1
        
        if not success:
            self.current_state = JobState.FAILED
            return
        
        # Advance state based on job type
        state_transitions = {
            JobType.IMAGE_GENERATION: JobState.CREATED,  # Stay in created for mockups
            JobType.MOCKUP_GENERATION: JobState.MOCKUP_GENERATED,
            JobType.WOOCOMMERCE_SYNC: JobState.SYNCED_TO_WOOCOMMERCE,
            JobType.SEO_OPTIMIZATION: JobState.SEO_ENHANCED,
            JobType.WORDPRESS_UPLOAD: self.current_state  # Upload doesn't change main state
        }
        
        new_state = state_transitions.get(job_type, self.current_state)
        if new_state != self.current_state:
            logger.info(f"Job lineage {self.image_hash} advanced from {self.current_state.value} to {new_state.value}")
            self.current_state = new_state


class JobFlowController:
    """
    Prevents queue loops and manages job flow dependencies
    Ensures jobs only move forward in the processing pipeline
    """
    
    def __init__(self, cleanup_age_hours: int = 24):
        """
        Initialize job flow controller
        
        Args:
            cleanup_age_hours: Hours after which completed jobs are cleaned up
        """
        self.cleanup_age_hours = cleanup_age_hours
        self.job_lineages: Dict[str, JobLineage] = {}  # image_hash -> lineage
        self.blocked_jobs: Dict[str, List[Dict[str, Any]]] = {}  # Track blocked attempts
        self.stats = {
            'jobs_processed': 0,
            'jobs_blocked': 0,
            'loops_prevented': 0,
            'cleanup_runs': 0
        }
        
        logger.info("Job Flow Controller initialized")
    
    def generate_image_hash(self, image_bytes: bytes, user_id: int) -> str:
        """Generate consistent hash for image+user combination"""
        hasher = hashlib.sha256()
        hasher.update(image_bytes)
        hasher.update(str(user_id).encode())
        return hasher.hexdigest()[:16]  # Short hash for efficiency
    
    def can_process_job(self, image_bytes: bytes, user_id: int, job_type: JobType, 
                       context: Dict[str, Any] = None) -> tuple[bool, str]:
        """
        Check if a job can be processed without creating loops
        
        Returns:
            (can_process: bool, reason: str)
        """
        image_hash = self.generate_image_hash(image_bytes, user_id)
        
        # Get or create lineage
        if image_hash not in self.job_lineages:
            self.job_lineages[image_hash] = JobLineage(
                image_hash=image_hash,
                user_id=user_id,
                current_state=JobState.CREATED
            )
        
        lineage = self.job_lineages[image_hash]
        
        # Check if job can be processed
        if not lineage.can_process(job_type):
            self.stats['jobs_blocked'] += 1
            
            # Track why it was blocked
            if image_hash not in self.blocked_jobs:
                self.blocked_jobs[image_hash] = []
            
            block_reason = self._get_block_reason(lineage, job_type)
            self.blocked_jobs[image_hash].append({
                'job_type': job_type.value,
                'blocked_at': datetime.utcnow(),
                'reason': block_reason,
                'context': context or {}
            })
            
            if "retry limit" in block_reason:
                self.stats['loops_prevented'] += 1
                
            logger.warning(f"Job blocked: {job_type.value} for {image_hash} - {block_reason}")
            return False, block_reason
        
        self.stats['jobs_processed'] += 1
        logger.info(f"Job approved: {job_type.value} for {image_hash} (state: {lineage.current_state.value})")
        return True, "approved"
    
    def _get_block_reason(self, lineage: JobLineage, job_type: JobType) -> str:
        """Generate human-readable reason for job blocking"""
        retry_count = lineage.retry_counts.get(job_type, 0)
        
        if retry_count >= lineage.max_retries:
            return f"Maximum retry limit reached ({retry_count}/{lineage.max_retries}) for {job_type.value}"
        
        if not lineage._check_state_progression(job_type):
            return f"Invalid state progression: cannot process {job_type.value} in state {lineage.current_state.value}"
        
        return "Unknown blocking reason"
    
    def mark_job_completed(self, image_bytes: bytes, user_id: int, job_type: JobType, 
                          success: bool = True, context: Dict[str, Any] = None):
        """
        Mark a job as completed and advance the lineage state
        
        Args:
            image_bytes: Original image bytes
            user_id: User ID
            job_type: Type of job that completed
            success: Whether the job succeeded
            context: Additional context about the job
        """
        image_hash = self.generate_image_hash(image_bytes, user_id)
        
        if image_hash not in self.job_lineages:
            logger.warning(f"Attempting to mark unknown job as completed: {job_type.value} for {image_hash}")
            return
        
        lineage = self.job_lineages[image_hash]
        lineage.advance_state(job_type, success)
        
        status = "succeeded" if success else "failed"
        logger.info(f"Job {status}: {job_type.value} for {image_hash} (new state: {lineage.current_state.value})")
        
        # Check if this completes the job entirely
        if lineage.current_state in [JobState.COMPLETED, JobState.FAILED, JobState.SEO_ENHANCED]:
            logger.info(f"Job lineage completed for {image_hash}")
    
    def get_job_status(self, image_bytes: bytes, user_id: int) -> Optional[Dict[str, Any]]:
        """Get current status of a job lineage"""
        image_hash = self.generate_image_hash(image_bytes, user_id)
        
        if image_hash not in self.job_lineages:
            return None
        
        lineage = self.job_lineages[image_hash]
        return {
            'image_hash': image_hash,
            'user_id': user_id,
            'current_state': lineage.current_state.value,
            'processed_types': [jt.value for jt in lineage.processed_types],
            'retry_counts': {jt.value: count for jt, count in lineage.retry_counts.items()},
            'created_at': lineage.created_at.isoformat(),
            'last_update': lineage.last_update.isoformat(),
            'blocked_attempts': len(self.blocked_jobs.get(image_hash, []))
        }
    
    def cleanup_old_jobs(self):
        """Clean up old completed job lineages"""
        cleanup_before = datetime.utcnow() - timedelta(hours=self.cleanup_age_hours)
        
        to_remove = []
        for image_hash, lineage in self.job_lineages.items():
            if (lineage.last_update < cleanup_before and 
                lineage.current_state in [JobState.COMPLETED, JobState.FAILED, JobState.SEO_ENHANCED]):
                to_remove.append(image_hash)
        
        for image_hash in to_remove:
            del self.job_lineages[image_hash]
            if image_hash in self.blocked_jobs:
                del self.blocked_jobs[image_hash]
        
        if to_remove:
            self.stats['cleanup_runs'] += 1
            logger.info(f"Cleaned up {len(to_remove)} old job lineages")
    
    def get_controller_stats(self) -> Dict[str, Any]:
        """Get controller statistics and health info"""
        return {
            'active_lineages': len(self.job_lineages),
            'blocked_jobs_tracked': len(self.blocked_jobs),
            'stats': self.stats.copy(),
            'state_distribution': self._get_state_distribution(),
            'top_blocked_reasons': self._get_top_blocked_reasons()
        }
    
    def _get_state_distribution(self) -> Dict[str, int]:
        """Get distribution of job states"""
        distribution = {}
        for lineage in self.job_lineages.values():
            state = lineage.current_state.value
            distribution[state] = distribution.get(state, 0) + 1
        return distribution
    
    def _get_top_blocked_reasons(self) -> List[Dict[str, Any]]:
        """Get most common reasons for job blocking"""
        reason_counts = {}
        
        for blocked_list in self.blocked_jobs.values():
            for blocked_job in blocked_list:
                reason = blocked_job['reason']
                reason_counts[reason] = reason_counts.get(reason, 0) + 1
        
        # Sort by count and return top 5
        return [
            {'reason': reason, 'count': count}
            for reason, count in sorted(reason_counts.items(), 
                                      key=lambda x: x[1], reverse=True)[:5]
        ]


# Global instance for use across the application
_global_job_flow_controller = None


def get_job_flow_controller() -> JobFlowController:
    """Get global job flow controller instance"""
    global _global_job_flow_controller
    
    if _global_job_flow_controller is None:
        _global_job_flow_controller = JobFlowController()
    
    return _global_job_flow_controller