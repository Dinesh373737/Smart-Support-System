from retrieval.faq_retriever import retrieve_faq
from scheduler.priority_queue import PriorityQueueScheduler
from llm.llm_generator import llm_generate, llm_generate_with_faq
import joblib

# -------------------------------
# Load trained ML models
# -------------------------------
domain_model = joblib.load("models/domain_classifier.pkl")
urgency_model = joblib.load("models/urgency_classifier.pkl")

# -------------------------------
# Initialize scheduler (max-heap priority queue)
# -------------------------------
scheduler = PriorityQueueScheduler()

# -------------------------------
# FAQ thresholds
# -------------------------------
FAQ_STRONG_THRESHOLD = 0.75
FAQ_WEAK_THRESHOLD = 0.6

# -------------------------------
# Priority mapping
# -------------------------------
PRIORITY_MAP = {
    "high": 3,
    "medium": 2,
    "low": 1
}

# -------------------------------
# Rule-based overrides
# -------------------------------
def rule_based_domain_override(query: str):
    q = query.lower()

    if any(k in q for k in ["payment", "money", "transaction", "upi", "bank"]):
        return "payments"

    if any(k in q for k in ["health", "medical", "emergency", "safety"]):
        return "health"

    return None


def rule_based_urgency_override(query: str):
    q = query.lower()

    high_keywords = [
        "deducted", "debited", "unauthorized",
        "hacked", "fraud", "lost money", "blocked"
    ]

    medium_keywords = [
        "pending", "unable", "not able", "failed",
        "error", "forgot pin", "reset pin", "otp"
    ]

    low_keywords = [
        "what is", "how does", "how to",
        "benefits", "explain", "information", "guide"
    ]

    if any(k in q for k in high_keywords):
        return "high"

    if any(k in q for k in medium_keywords):
        return "medium"

    if any(k in q for k in low_keywords):
        return "low"

    return None


# -------------------------------
# Main pipeline
# -------------------------------
def process_user_query(query: str) -> dict:

    # ---- Domain classification ----
    domain_override = rule_based_domain_override(query)
    domain = domain_override if domain_override else domain_model.predict([query])[0]

    # ---- Urgency classification ----
    urgency_override = rule_based_urgency_override(query)
    urgency = urgency_override if urgency_override else urgency_model.predict([query])[0]

    # ---- FAQ retrieval ----
    faq, score = retrieve_faq(query, domain)

    # ---- Response generation ----
    if faq and score >= FAQ_STRONG_THRESHOLD:
        response = faq["answer"]

    elif faq and score >= FAQ_WEAK_THRESHOLD:
        response = llm_generate_with_faq(
            query=query,
            faq_answer=faq["answer"],
            max_words=50
        )

    else:
        if urgency == "high":
            response = llm_generate(query, max_words=40, concise=True)
        elif urgency == "medium":
            response = llm_generate(query, max_words=70, concise=True)
        else:
            response = llm_generate(query, max_words=120, concise=False)

    # ---- Priority queue insertion ----
    job = {
        "query": query,
        "domain": domain,
        "urgency": urgency,
        "priority": PRIORITY_MAP[urgency],
        "response": response
    }

    scheduler.add_job(job)
    return job


def serve_next_job():
    return scheduler.get_next_job()


def get_scheduler_statistics():
    """Get current statistics from the scheduler"""
    return scheduler.get_statistics()


def reset_scheduler_statistics():
    """Reset scheduler statistics"""
    scheduler.reset_statistics()
