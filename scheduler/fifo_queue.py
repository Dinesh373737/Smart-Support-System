import time
from typing import Dict, Optional
from collections import deque

class FIFOQueueScheduler:
    """
    FIFO (First-In-First-Out) Queue implementation for comparison.
    Processes queries in arrival order, ignoring urgency.
    
    This is used ONLY for performance analysis, not for serving users.
    """
    
    def __init__(self):
        self.queue = deque()
        
        # Statistics tracking
        self.total_queries = 0
        self.queries_by_urgency = {"high": 0, "medium": 0, "low": 0}
        self.waiting_times = {"high": [], "medium": [], "low": []}
        self.execution_history = []
        self.max_history = 5
        self.insertion_times = []  # Track insertion time for each add_job operation
    
    def add_job(self, job: Dict):
        """
        Add a job to the end of the queue
        
        Args:
            job: Dictionary containing query, domain, urgency, priority, response
        """
        # Track insertion time
        start_time = time.perf_counter()
        
        # Add timestamp when job is added to queue
        job['queued_at'] = time.time()
        
        # Update statistics
        self.total_queries += 1
        urgency = job['urgency']
        self.queries_by_urgency[urgency] += 1
        
        # Simple FIFO: append to end
        self.queue.append(job)
        
        # Record insertion time in milliseconds
        insertion_time = (time.perf_counter() - start_time) * 1000
        self.insertion_times.append(insertion_time)
    
    def get_next_job(self) -> Optional[Dict]:
        """
        Get the next job from the front of the queue
        
        Returns:
            Job dictionary or None if queue is empty
        """
        if not self.queue:
            return None
        
        # FIFO: pop from front
        job = self.queue.popleft()
        
        # Add timestamp when job is executed
        job['executed_at'] = time.time()
        
        # Calculate waiting time
        waiting_time = job['executed_at'] - job['queued_at']
        urgency = job['urgency']
        self.waiting_times[urgency].append(waiting_time)
        
        # Add to execution history
        self.execution_history.append({
            'query': job['query'],
            'urgency': job['urgency'],
            'domain': job['domain'],
            'waiting_time': waiting_time,
            'executed_at': job['executed_at']
        })
        
        # Keep only last N entries
        if len(self.execution_history) > self.max_history:
            self.execution_history.pop(0)
        
        return job
    
    def get_statistics(self) -> Dict:
        """
        Get current statistics
        
        Returns:
            Dictionary containing all statistics
        """
        # Calculate average waiting times
        avg_waiting_times = {}
        for urgency in ['high', 'medium', 'low']:
            times = self.waiting_times[urgency]
            avg_waiting_times[urgency] = sum(times) / len(times) if times else 0.0
        
        return {
            'total_queries': self.total_queries,
            'queries_by_urgency': self.queries_by_urgency.copy(),
            'avg_waiting_times': avg_waiting_times,
            'last_executed': self.execution_history.copy(),
            'queue_size': len(self.queue),
            'insertion_times': self.insertion_times.copy()
        }
    
    def reset_statistics(self):
        """Reset all statistics"""
        self.total_queries = 0
        self.queries_by_urgency = {"high": 0, "medium": 0, "low": 0}
        self.waiting_times = {"high": [], "medium": [], "low": []}
        self.execution_history = []
        self.insertion_times = []
    
    def size(self) -> int:
        """Get current queue size"""
        return len(self.queue)
    
    def is_empty(self) -> bool:
        """Check if queue is empty"""
        return len(self.queue) == 0
