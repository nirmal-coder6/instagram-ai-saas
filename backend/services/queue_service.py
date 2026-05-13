"""Redis Queue service for background job processing."""
import redis
from rq import Queue
from typing import Optional, Any, Callable
from loguru import logger

from backend.config import settings


class QueueService:
    """Redis Queue service."""

    def __init__(self):
        self.redis_conn = redis.from_url(settings.redis_url)
        self.default_queue = Queue("default", connection=self.redis_conn)
        self.automation_queue = Queue("automation", connection=self.redis_conn)
        self.ai_queue = Queue("ai", connection=self.redis_conn)

    def enqueue(
        self,
        func: Callable,
        *args,
        queue: str = "default",
        **kwargs
    ):
        """Enqueue a job to the specified queue."""
        q = Queue(queue, connection=self.redis_conn)
        job = q.enqueue(func, *args, **kwargs)
        logger.info(f"Enqueued job {job.id} to {queue} queue")
        return job

    def enqueue_automation(self, func: Callable, *args, **kwargs):
        """Enqueue automation job."""
        return self.enqueue(func, *args, queue="automation", **kwargs)

    def enqueue_ai(self, func: Callable, *args, **kwargs):
        """Enqueue AI job."""
        return self.enqueue(func, *args, queue="ai", **kwargs)

    def get_job_status(self, job_id: str) -> Optional[str]:
        """Get status of a job."""
        job = self.default_queue.fetch_job(job_id)
        if job:
            return job.get_status()
        return None

    def get_queue_stats(self) -> dict:
        """Get queue statistics."""
        return {
            "default": {
                "jobs": len(self.default_queue),
                "failed": self.default_queue.failed_job_registry.count,
                "finished": self.default_queue.finished_job_registry.count
            },
            "automation": {
                "jobs": len(self.automation_queue),
                "failed": self.automation_queue.failed_job_registry.count,
                "finished": self.automation_queue.finished_job_registry.count
            },
            "ai": {
                "jobs": len(self.ai_queue),
                "failed": self.ai_queue.failed_job_registry.count,
                "finished": self.ai_queue.finished_job_registry.count
            }
        }

    def health_check(self) -> bool:
        """Check Redis connection."""
        try:
            self.redis_conn.ping()
            return True
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False


# Global service instance
queue_service = QueueService()