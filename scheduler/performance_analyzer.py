"""
Performance analyzer for comparing FIFO, Sorted List, and Max Heap schedulers.
Implements controlled queue growth strategy: preload test queries, then process one per user submission.
"""

import time
import copy
from typing import Dict, List
from scheduler.priority_queue import PriorityQueueScheduler
from scheduler.fifo_queue import FIFOQueueScheduler
from scheduler.sorted_list import SortedListScheduler
from data.test_queries import get_test_queries

# Priority mapping (same as in process_query.py)
PRIORITY_MAP = {
    "high": 3,
    "medium": 2,
    "low": 1
}

class PerformanceAnalyzer:
    """
    Analyzes and compares performance of different scheduling algorithms
    using controlled queue growth strategy
    """
    
    def __init__(self):
        self.test_queries = get_test_queries()
        
        # Create persistent scheduler instances
        self.schedulers = {
            'max_heap': PriorityQueueScheduler(),
            'fifo': FIFOQueueScheduler(),
            'sorted_list': SortedListScheduler()
        }
        
        # Track metrics over time
        self.metrics = {
            'max_heap': {
                'queue_sizes': [],
                'insertion_times': [],
                'processing_times': [],
                'waiting_times': {'high': [], 'medium': [], 'low': []}
            },
            'fifo': {
                'queue_sizes': [],
                'insertion_times': [],
                'processing_times': [],
                'waiting_times': {'high': [], 'medium': [], 'low': []}
            },
            'sorted_list': {
                'queue_sizes': [],
                'insertion_times': [],
                'processing_times': [],
                'waiting_times': {'high': [], 'medium': [], 'low': []}
            }
        }
        
        # Initialize with test queries
        self._initialize_with_test_queries()
        
    def _create_job_from_query(self, query_data: Dict) -> Dict:
        """
        Create a job dictionary from query data
        (Simulates the ML pipeline output without actually running it)
        """
        return {
            'query': query_data['query'],
            'domain': query_data['expected_domain'],
            'urgency': query_data['expected_urgency'],
            'priority': PRIORITY_MAP[query_data['expected_urgency']],
            'response': f"Simulated response for: {query_data['query'][:50]}..."
        }
    
    def _initialize_with_test_queries(self):
        """
        Preload all test queries into each scheduler without processing
        This creates the initial backlog
        """
        for query_data in self.test_queries:
            job = self._create_job_from_query(query_data)
            
            # Add to all three schedulers
            for algo_name, scheduler in self.schedulers.items():
                # Create a copy for each scheduler
                job_copy = copy.deepcopy(job)
                scheduler.add_job(job_copy)
        
        # Record initial state (after all insertions)
        for algo_name, scheduler in self.schedulers.items():
            stats = scheduler.get_statistics()
            
            # Record initial queue size
            self.metrics[algo_name]['queue_sizes'].append(stats['queue_size'])
            
            # Average insertion time from all test queries
            if stats['insertion_times']:
                avg_insertion = sum(stats['insertion_times']) / len(stats['insertion_times'])
                self.metrics[algo_name]['insertion_times'].append(avg_insertion)
            else:
                self.metrics[algo_name]['insertion_times'].append(0.0)
            
            # No processing yet, so processing time is 0
            self.metrics[algo_name]['processing_times'].append(0.0)
            
            # No waiting times yet
            for urgency in ['high', 'medium', 'low']:
                self.metrics[algo_name]['waiting_times'][urgency].append(0.0)
    
    def add_user_query(self, query_text: str):
        """
        Add a user query and process ONE query from each scheduler
        This implements the controlled queue growth: net +1 per submission
        
        Args:
            query_text: The user's query text
        """
        # Create a simulated job for the user query
        # In real scenario, this would come from ML pipeline
        user_job = {
            'query': query_text,
            'domain': 'general',  # Would be classified by ML
            'urgency': 'medium',  # Would be classified by ML
            'priority': PRIORITY_MAP['medium'],
            'response': f"Response for: {query_text[:50]}..."
        }
        
        # For each scheduler: add one, process one
        for algo_name, scheduler in self.schedulers.items():
            # Add the new query
            job_copy = copy.deepcopy(user_job)
            scheduler.add_job(job_copy)
            
            # Process exactly ONE query
            start_time = time.perf_counter()
            processed_job = scheduler.get_next_job()
            processing_time = (time.perf_counter() - start_time) * 1000  # milliseconds
            
            # Get updated statistics
            stats = scheduler.get_statistics()
            
            # Record metrics
            self.metrics[algo_name]['queue_sizes'].append(stats['queue_size'])
            
            # Get the most recent insertion time
            if stats['insertion_times']:
                self.metrics[algo_name]['insertion_times'].append(stats['insertion_times'][-1])
            else:
                self.metrics[algo_name]['insertion_times'].append(0.0)
            
            self.metrics[algo_name]['processing_times'].append(processing_time)
            
            # Record current average waiting times
            for urgency in ['high', 'medium', 'low']:
                self.metrics[algo_name]['waiting_times'][urgency].append(
                    stats['avg_waiting_times'][urgency]
                )
    
    def get_graph_data(self) -> Dict:
        """
        Get formatted data for graphs
        
        Returns:
            Dictionary containing data for all three graphs
        """
        # X-axis: queue sizes (should be monotonically increasing or stable)
        # Use FIFO queue sizes as reference (all should be same)
        queue_sizes = self.metrics['fifo']['queue_sizes']
        
        # Graph 1: Insertion Time vs Number of Queries
        graph1_data = {
            'labels': queue_sizes,
            'datasets': [
                {
                    'label': 'FIFO Queue',
                    'data': self.metrics['fifo']['insertion_times'],
                    'borderColor': 'rgb(255, 99, 132)',
                    'backgroundColor': 'rgba(255, 99, 132, 0.1)',
                    'tension': 0.1
                },
                {
                    'label': 'Sorted List',
                    'data': self.metrics['sorted_list']['insertion_times'],
                    'borderColor': 'rgb(255, 159, 64)',
                    'backgroundColor': 'rgba(255, 159, 64, 0.1)',
                    'tension': 0.1
                },
                {
                    'label': 'Max Heap',
                    'data': self.metrics['max_heap']['insertion_times'],
                    'borderColor': 'rgb(75, 192, 192)',
                    'backgroundColor': 'rgba(75, 192, 192, 0.1)',
                    'tension': 0.1
                }
            ]
        }
        
        # Graph 2: Processing Time vs Number of Queries
        graph2_data = {
            'labels': queue_sizes,
            'datasets': [
                {
                    'label': 'FIFO Queue',
                    'data': self.metrics['fifo']['processing_times'],
                    'borderColor': 'rgb(255, 99, 132)',
                    'backgroundColor': 'rgba(255, 99, 132, 0.1)',
                    'tension': 0.1
                },
                {
                    'label': 'Sorted List',
                    'data': self.metrics['sorted_list']['processing_times'],
                    'borderColor': 'rgb(255, 159, 64)',
                    'backgroundColor': 'rgba(255, 159, 64, 0.1)',
                    'tension': 0.1
                },
                {
                    'label': 'Max Heap',
                    'data': self.metrics['max_heap']['processing_times'],
                    'borderColor': 'rgb(75, 192, 192)',
                    'backgroundColor': 'rgba(75, 192, 192, 0.1)',
                    'tension': 0.1
                }
            ]
        }
        
        # Graph 3: Average Waiting Time vs Urgency (using most recent data)
        # Get the latest waiting time for each urgency level
        latest_idx = -1 if queue_sizes else 0
        
        fifo_high = self.metrics['fifo']['waiting_times']['high'][latest_idx] if self.metrics['fifo']['waiting_times']['high'] else 0
        fifo_medium = self.metrics['fifo']['waiting_times']['medium'][latest_idx] if self.metrics['fifo']['waiting_times']['medium'] else 0
        fifo_low = self.metrics['fifo']['waiting_times']['low'][latest_idx] if self.metrics['fifo']['waiting_times']['low'] else 0
        
        heap_high = self.metrics['max_heap']['waiting_times']['high'][latest_idx] if self.metrics['max_heap']['waiting_times']['high'] else 0
        heap_medium = self.metrics['max_heap']['waiting_times']['medium'][latest_idx] if self.metrics['max_heap']['waiting_times']['medium'] else 0
        heap_low = self.metrics['max_heap']['waiting_times']['low'][latest_idx] if self.metrics['max_heap']['waiting_times']['low'] else 0
        
        graph3_data = {
            'labels': ['High Urgency', 'Medium Urgency', 'Low Urgency'],
            'datasets': [
                {
                    'label': 'FIFO Queue',
                    'data': [fifo_high, fifo_medium, fifo_low],
                    'backgroundColor': 'rgba(255, 99, 132, 0.7)',
                    'borderColor': 'rgb(255, 99, 132)',
                    'borderWidth': 2
                },
                {
                    'label': 'Max Heap',
                    'data': [heap_high, heap_medium, heap_low],
                    'backgroundColor': 'rgba(75, 192, 192, 0.7)',
                    'borderColor': 'rgb(75, 192, 192)',
                    'borderWidth': 2
                }
            ]
        }
        
        return {
            'graph1': graph1_data,
            'graph2': graph2_data,
            'graph3': graph3_data,
            'summary': {
                'total_test_queries': len(self.test_queries),
                'current_queue_size': queue_sizes[-1] if queue_sizes else 0,
                'user_queries_processed': len(queue_sizes) - 1 if len(queue_sizes) > 1 else 0
            }
        }
    
    def reset(self):
        """Reset all analysis data and reinitialize"""
        # Create fresh scheduler instances
        self.schedulers = {
            'max_heap': PriorityQueueScheduler(),
            'fifo': FIFOQueueScheduler(),
            'sorted_list': SortedListScheduler()
        }
        
        # Reset metrics
        self.metrics = {
            'max_heap': {
                'queue_sizes': [],
                'insertion_times': [],
                'processing_times': [],
                'waiting_times': {'high': [], 'medium': [], 'low': []}
            },
            'fifo': {
                'queue_sizes': [],
                'insertion_times': [],
                'processing_times': [],
                'waiting_times': {'high': [], 'medium': [], 'low': []}
            },
            'sorted_list': {
                'queue_sizes': [],
                'insertion_times': [],
                'processing_times': [],
                'waiting_times': {'high': [], 'medium': [], 'low': []}
            }
        }
        
        # Reinitialize with test queries
        self._initialize_with_test_queries()

# Global instance for the application
performance_analyzer = PerformanceAnalyzer()
