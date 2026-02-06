import time
from typing import List, Dict, Optional
from collections import defaultdict

class PriorityQueueScheduler:
    """
    Max Heap Priority Queue implementation for customer support queries.
    Higher urgency queries are processed first.
    
    Priority levels:
    - High urgency: priority = 3
    - Medium urgency: priority = 2
    - Low urgency: priority = 1
    """
    
    def __init__(self):
        self.heap = []  # List to store heap elements
        self.counter = 0  # FIFO ordering for same priority
        
        # Statistics tracking
        self.total_queries = 0
        self.queries_by_urgency = {"high": 0, "medium": 0, "low": 0}
        self.waiting_times = {"high": [], "medium": [], "low": []}
        self.execution_history = []  # Last N executed queries
        self.max_history = 5
        self.insertion_times = []  # Track insertion time for each add_job operation
        
    def _parent(self, i: int) -> int:
        """Get parent index"""
        return (i - 1) // 2
    
    def _left_child(self, i: int) -> int:
        """Get left child index"""
        return 2 * i + 1
    
    def _right_child(self, i: int) -> int:
        """Get right child index"""
        return 2 * i + 2
    
    def _swap(self, i: int, j: int):
        """Swap two elements in heap"""
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
    
    def _heapify_up(self, index: int):
        """
        Bottom-up heapify (used after insertion)
        Maintains max-heap property by moving element up
        """
        while index > 0:
            parent_idx = self._parent(index)
            
            # Compare: (priority, -counter) for max heap with FIFO for same priority
            current_priority = self.heap[index][0]
            current_counter = self.heap[index][1]
            parent_priority = self.heap[parent_idx][0]
            parent_counter = self.heap[parent_idx][1]
            
            # Max heap: parent should have higher priority
            # If same priority, earlier counter (lower value) should be parent
            if (current_priority > parent_priority or 
                (current_priority == parent_priority and current_counter < parent_counter)):
                self._swap(index, parent_idx)
                index = parent_idx
            else:
                break
    
    def _heapify_down(self, index: int):
        """
        Top-down heapify (used after deletion)
        Maintains max-heap property by moving element down
        """
        size = len(self.heap)
        
        while True:
            largest = index
            left = self._left_child(index)
            right = self._right_child(index)
            
            # Compare with left child
            if left < size:
                largest_priority = self.heap[largest][0]
                largest_counter = self.heap[largest][1]
                left_priority = self.heap[left][0]
                left_counter = self.heap[left][1]
                
                if (left_priority > largest_priority or
                    (left_priority == largest_priority and left_counter < largest_counter)):
                    largest = left
            
            # Compare with right child
            if right < size:
                largest_priority = self.heap[largest][0]
                largest_counter = self.heap[largest][1]
                right_priority = self.heap[right][0]
                right_counter = self.heap[right][1]
                
                if (right_priority > largest_priority or
                    (right_priority == largest_priority and right_counter < largest_counter)):
                    largest = right
            
            # If largest is not current index, swap and continue
            if largest != index:
                self._swap(index, largest)
                index = largest
            else:
                break
    
    def add_job(self, job: Dict):
        """
        Insert a job into the priority queue using bottom-up heapify
        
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
        
        # Insert into heap: (priority, counter, job)
        # Higher priority value means higher urgency
        heap_element = (job['priority'], self.counter, job)
        self.heap.append(heap_element)
        self.counter += 1
        
        # Heapify up to maintain max-heap property
        self._heapify_up(len(self.heap) - 1)
        
        # Record insertion time in milliseconds
        insertion_time = (time.perf_counter() - start_time) * 1000
        self.insertion_times.append(insertion_time)
    
    def get_next_job(self) -> Optional[Dict]:
        """
        Extract the highest priority job from the queue
        
        Returns:
            Job dictionary or None if queue is empty
        """
        if not self.heap:
            return None
        
        # Get the root (highest priority)
        if len(self.heap) == 1:
            job = self.heap.pop()[2]
        else:
            # Swap root with last element
            self._swap(0, len(self.heap) - 1)
            job = self.heap.pop()[2]
            
            # Heapify down from root
            if self.heap:
                self._heapify_down(0)
        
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
        Get current statistics for dashboard
        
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
            'queue_size': len(self.heap),
            'insertion_times': self.insertion_times.copy()
        }
    
    def reset_statistics(self):
        """Reset all statistics (useful for testing/demo)"""
        self.total_queries = 0
        self.queries_by_urgency = {"high": 0, "medium": 0, "low": 0}
        self.waiting_times = {"high": [], "medium": [], "low": []}
        self.execution_history = []
        self.insertion_times = []
    
    def size(self) -> int:
        """Get current queue size"""
        return len(self.heap)
    
    def is_empty(self) -> bool:
        """Check if queue is empty"""
        return len(self.heap) == 0
