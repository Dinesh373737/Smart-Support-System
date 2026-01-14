import heapq

class PriorityQueueScheduler:
    def __init__(self):
        self.heap = []
        self.counter = 0  # FIFO for same priority

    def add_job(self, job):
        # Higher priority → larger number → earlier pop
        heapq.heappush(self.heap, (-job["priority"], self.counter, job))
        self.counter += 1

    def get_next_job(self):
        if not self.heap:
            return None
        return heapq.heappop(self.heap)[2]
