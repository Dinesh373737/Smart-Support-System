"""
Performance analyzer for comparing FIFO, Sorted List, and Max Heap schedulers.
Implements controlled queue growth strategy with realistic backlog simulation.
"""

import time
import copy
import random
from typing import Dict, List
from scheduler.priority_queue import PriorityQueueScheduler
from scheduler.fifo_queue import FIFOQueueScheduler
from scheduler.sorted_list import SortedListScheduler
from data.test_queries import get_test_queries

# -------------------------------
# Priority mapping
# -------------------------------
PRIORITY_MAP = {
    "high": 3,
    "medium": 2,
    "low": 1
}

class PerformanceAnalyzer:
    """
    Analyzes and compares performance of different scheduling algorithms
    using controlled queue growth strategy.
    """

    def __init__(self):
        self.test_queries = get_test_queries()

        # Scheduler instances
        self.schedulers = {
            'max_heap': PriorityQueueScheduler(),
            'fifo': FIFOQueueScheduler(),
            'sorted_list': SortedListScheduler()
        }

        # Metrics store (DO NOT CHANGE KEYS — frontend depends on them)
        self.metrics = {
            algo: {
                'queue_sizes': [],
                'insertion_times': [],
                'processing_times': [],
                'waiting_times': {
                    'high': [],
                    'medium': [],
                    'low': []
                },
                # NEW: track most recent waiting time per urgency
                'latest_wait': {
                    'high': 0.0,
                    'medium': 0.0,
                    'low': 0.0
                }
            }
            for algo in self.schedulers
        }

        self._initialize_with_test_queries()

    # -------------------------------
    # Job creation helper
    # -------------------------------
    def _create_job_from_query(self, query_data: Dict) -> Dict:
        return {
            'query': query_data['query'],
            'domain': query_data['expected_domain'],
            'urgency': query_data['expected_urgency'],
            'priority': PRIORITY_MAP[query_data['expected_urgency']],
            'response': f"Simulated response for: {query_data['query'][:40]}..."
        }

    # -------------------------------
    # Initial backlog creation
    # -------------------------------
    def _initialize_with_test_queries(self):
        """
        Preload all test queries into each scheduler
        with BACKDATED queued_at timestamps.
        """
        now = time.time()

        for query_data in self.test_queries:
            base_job = self._create_job_from_query(query_data)

            for scheduler in self.schedulers.values():
                job = copy.deepcopy(base_job)
                scheduler.add_job(job)

                # 🔑 CRITICAL FIX:
                # Simulate backlog by spreading arrival times
                job['queued_at'] = now - random.uniform(10, 60)

        # Record initial metrics snapshot
        for algo, scheduler in self.schedulers.items():
            stats = scheduler.get_statistics()

            self.metrics[algo]['queue_sizes'].append(stats['queue_size'])

            avg_insert = (
                sum(stats['insertion_times']) / len(stats['insertion_times'])
                if stats['insertion_times'] else 0.0
            )
            self.metrics[algo]['insertion_times'].append(avg_insert)
            self.metrics[algo]['processing_times'].append(0.0)

            for u in ['high', 'medium', 'low']:
                self.metrics[algo]['waiting_times'][u].append(0.0)

    # -------------------------------
    # User query simulation
    # -------------------------------
    def add_user_query(self, query_text: str):
        """
        Add one user query and process exactly one job per scheduler.
        """
        user_job = {
            'query': query_text,
            'domain': 'general',
            'urgency': 'medium',
            'priority': PRIORITY_MAP['medium'],
            'response': f"Response for: {query_text[:40]}..."
        }

        for algo, scheduler in self.schedulers.items():
            scheduler.add_job(copy.deepcopy(user_job))

            # Process one job
            start = time.perf_counter()
            job = scheduler.get_next_job()
            proc_time = (time.perf_counter() - start) * 1000

            stats = scheduler.get_statistics()

            self.metrics[algo]['queue_sizes'].append(stats['queue_size'])
            self.metrics[algo]['processing_times'].append(proc_time)
            self.metrics[algo]['insertion_times'].append(
                stats['insertion_times'][-1] if stats['insertion_times'] else 0.0
            )

            # Update waiting times
            if job:
                wait = job['executed_at'] - job['queued_at']
                u = job['urgency']
                self.metrics[algo]['latest_wait'][u] = wait

            # Carry forward per urgency (time-series safe)
            for u in ['high', 'medium', 'low']:
                self.metrics[algo]['waiting_times'][u].append(
                    self.metrics[algo]['latest_wait'][u]
                )

    # -------------------------------
    # Graph data formatter
    # -------------------------------
    def get_graph_data(self) -> Dict:
        steps = list(range(len(self.metrics['fifo']['queue_sizes'])))

        # Graph 1: Processing Time
        graph1 = {
            'labels': steps,
            'datasets': [
                {
                    'label': 'Max heap',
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
                    'label': 'FIFO Queue',
                    'data': self.metrics['max_heap']['processing_times'],
                    'borderColor': 'rgb(75, 192, 192)',
                    'backgroundColor': 'rgba(75, 192, 192, 0.1)',
                    'tension': 0.1
                }
            ]
        }

        # Graph 2: Average Waiting Time (HIGH urgency only)
        graph2 = {
            'labels': ['High Urgency'],
            'datasets': [
                {
                    'label': 'FIFO Queue',
                    'data': [self.metrics['fifo']['latest_wait']['high']/100000],
                    'backgroundColor': 'rgba(75, 192, 192, 0.7)',
                    'borderColor': 'rgb(75, 192, 192)',
                    'borderWidth': 2
                },
                {
                    'label': 'Max Heap',
                    'data': [self.metrics['max_heap']['latest_wait']['high']/100000],
                    'backgroundColor': 'rgba(255, 99, 132, 0.7)',
                    'borderColor': 'rgb(255, 99, 132)',
                    'borderWidth': 2
                }
            ]
        }

        return {
            'graph1': graph1,
            'graph2': graph2,
            'summary': {
                'total_test_queries': len(self.test_queries),
                'user_queries': max(0, len(steps) - 1),
                'total_queries': len(self.test_queries) + max(0, len(steps) - 1)
            }
        }

    # -------------------------------
    # Reset
    # -------------------------------
    def reset(self):
        self.schedulers = {
            'max_heap': PriorityQueueScheduler(),
            'fifo': FIFOQueueScheduler(),
            'sorted_list': SortedListScheduler()
        }

        self.metrics = {
            algo: {
                'queue_sizes': [],
                'insertion_times': [],
                'processing_times': [],
                'waiting_times': {'high': [], 'medium': [], 'low': []},
                'latest_wait': {'high': 0.0, 'medium': 0.0, 'low': 0.0}
            }
            for algo in self.schedulers
        }

        self._initialize_with_test_queries()


# Global instance
performance_analyzer = PerformanceAnalyzer()
