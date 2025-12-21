import time

from retrieval.faq_retriever import retrieve_faq
from scheduler.heap_scheduler import JobScheduler
from llm.llm_generator import llm_generate, llm_generate_with_faq

import joblib

# -------------------------------
# Load trained ML models
# -------------------------------
domain_model = joblib.load("models/domain_classifier.pkl")
urgency_model = joblib.load("models/urgency_classifier.pkl")

# -------------------------------
# Initialize scheduler (min-heap)
# -------------------------------
scheduler = JobScheduler()

# -------------------------------
# Thresholds
# -------------------------------
FAQ_STRONG_THRESHOLD = 0.75
FAQ_WEAK_THRESHOLD = 0.6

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

    low_keywords = [
        "what is", "how does", "explain",
        "benefits", "information", "guide"
    ]

    if any(k in q for k in high_keywords):
        return "high"

    if any(k in q for k in low_keywords):
        return "low"

    return None


def process_user_query(query: str) -> dict:
    """
    Full pipeline:
    - Domain classification
    - Urgency classification
    - FAQ retrieval
    - LLM / FAQ response generation
    - Deadline-aware scheduling
    """

    # -------------------------------
    # Step 1: Classify domain & urgency
    # -------------------------------
    domain_override = rule_based_domain_override(query)
    domain = domain_override if domain_override else domain_model.predict([query])[0]

    # --- Urgency classification ---
    urgency_override = rule_based_urgency_override(query)
    urgency = urgency_override if urgency_override else urgency_model.predict([query])[0]

    # -------------------------------
    # Step 2: Deadline assignment
    # -------------------------------
    now = time.time()

    if urgency == "high":
        deadline = now + 2        # very fast
    elif urgency == "medium":
        deadline = now + 5
    else:
        deadline = now + 8        # deprioritized

    # -------------------------------
    # Step 3: Retrieve FAQ
    # -------------------------------
    faq, score = retrieve_faq(query, domain)

    # -------------------------------
    # Step 4: Response generation logic
    # -------------------------------
    if faq and score >= FAQ_STRONG_THRESHOLD:
        # High confidence FAQ → instant
        response = faq["answer"]

    elif faq and score >= FAQ_WEAK_THRESHOLD:
        # Medium confidence FAQ → grounded LLM
        response = llm_generate_with_faq(
            query=query,
            faq_answer=faq["answer"],
            max_words=50
        )

    else:
        # No FAQ → urgency-based LLM behavior
        if urgency == "high":
            response = llm_generate(
                query=query,
                max_words=40,
                concise=True
            )

        elif urgency == "medium":
            response = llm_generate(
                query=query,
                max_words=70,
                concise=True
            )

        else:
            # Low urgency → slower + more detailed
            time.sleep(0.4)  # intentional deprioritization
            response = llm_generate(
                query=query,
                max_words=120,
                concise=False
            )

    # -------------------------------
    # Step 5: Push job to scheduler
    # -------------------------------
    job = {
        "query": query,
        "domain": domain,
        "urgency": urgency,
        "deadline": deadline,
        "response": response
    }

    scheduler.add_job(job)

    return job


def serve_next_job():
    """
    Pop the next job based on earliest deadline first (EDF).
    """
    return scheduler.get_next_job()
