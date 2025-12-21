import heapq
import time

class JobScheduler:
    def __init__(self):
        self.heap = []

    def add_job(self, job):
        """
        job must contain:
        - deadline (timestamp)
        """
        heapq.heappush(self.heap, (job["deadline"], job))

    def get_next_job(self):
        if not self.heap:
            return None
        return heapq.heappop(self.heap)[1]
