import time

URGENCY_TO_SECONDS = {
    "high": 5,      # immediate attention
    "medium": 30,   # moderate delay acceptable
    "low": 120      # can wait
}

def assign_deadline(urgency):
    return time.time() + URGENCY_TO_SECONDS.get(urgency, 60)
