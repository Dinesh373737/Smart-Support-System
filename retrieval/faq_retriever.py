import json
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load embedding model once
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Cache embeddings per domain
faq_cache = {}

def load_faqs(domain):
    path = f"data/faqs/{domain}.json"
    with open(path, "r", encoding="utf-8") as f:
        faqs = json.load(f)

    questions = [faq["question"] for faq in faqs]
    embeddings = embedder.encode(questions)

    faq_cache[domain] = {
        "faqs": faqs,
        "embeddings": embeddings
    }

def retrieve_faq(query, domain, threshold=0.7):
    # Load domain FAQs if not already loaded
    if domain not in faq_cache:
        load_faqs(domain)

    data = faq_cache[domain]
    query_emb = embedder.encode([query])

    scores = cosine_similarity(query_emb, data["embeddings"])[0]
    best_idx = scores.argmax()
    best_score = scores[best_idx]

    if best_score >= threshold:
        return data["faqs"][best_idx], float(best_score)
    else:
        return None, float(best_score)
