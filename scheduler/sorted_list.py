import time
from typing import Dict, Optional, List

class SortedListScheduler:
    """
    Sorted List implementation for comparison.
    Maintains queries in sorted order by priority.
    
    This demonstrates O(n) insertion complexity, showing why heap is better.
    Used ONLY for performance analysis, not for serving users.
    """
    
    def __init__(self):
        self.sorted_list: List[Dict] = []
        self.counter = 0  # For FIFO ordering within same priority
        
        # Statistics tracking
        self.total_queries = 0
        self.queries_by_urgency = {"high": 0, "medium": 0, "low": 0}
        self.waiting_times = {"high": [], "medium": [], "low": []}
        self.execution_history = []
        self.max_history = 5
        self.insertion_times = []  # Track insertion time for each add_job operation
    
    def add_job(self, job: Dict):
        """
        Insert a job in sorted order by priority (O(n) operation)
        
        Args:
            job: Dictionary containing query, domain, urgency, priority, response
        """
        # Track insertion time
        start_time = time.perf_counter()
        
        # Add timestamp when job is added to queue
        job['queued_at'] = time.time()
        job['counter'] = self.counter
        self.counter += 1
        
        # Update statistics
        self.total_queries += 1
        urgency = job['urgency']
        self.queries_by_urgency[urgency] += 1
        
        # Find correct position to insert (O(n) operation)
        # Higher priority should come first
        # For same priority, lower counter (earlier arrival) comes first
        insert_pos = 0
        for i, existing_job in enumerate(self.sorted_list):
            if (job['priority'] > existing_job['priority'] or
                (job['priority'] == existing_job['priority'] and 
                 job['counter'] < existing_job['counter'])):
                insert_pos = i
                break
            insert_pos = i + 1
        
        # Insert at the found position
        self.sorted_list.insert(insert_pos, job)
        
        # Record insertion time in milliseconds
        insertion_time = (time.perf_counter() - start_time) * 1000
        self.insertion_times.append(insertion_time)
    
    def get_next_job(self) -> Optional[Dict]:
        """
        Get the highest priority job (first element)
        
        Returns:
            Job dictionary or None if list is empty
        """
        if not self.sorted_list:
            return None
        
        # Get first element (highest priority)
        job = self.sorted_list.pop(0)
        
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
            'queue_size': len(self.sorted_list),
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
        """Get current list size"""
        return len(self.sorted_list)
    
    def is_empty(self) -> bool:
        """Check if list is empty"""
        return len(self.sorted_list) == 0
