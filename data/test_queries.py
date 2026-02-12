"""
Predefined test queries for performance analysis.
These queries are used to generate initial comparison data for graphs.
"""

TEST_QUERIES = [
    # ========== HIGH URGENCY QUERIES (Priority = 3) ==========
    {
        "query": "My money was debited but transaction failed",
        "expected_urgency": "high",
        "expected_domain": "payments"
    },
    {
        "query": "Unauthorized transaction detected in my account",
        "expected_urgency": "high",
        "expected_domain": "payments"
    },
    {
        "query": "Account has been hacked, need immediate help",
        "expected_urgency": "high",
        "expected_domain": "account"
    },
    {
        "query": "Money deducted twice for same transaction",
        "expected_urgency": "high",
        "expected_domain": "payments"
    },
    {
        "query": "Medical emergency, need health insurance details urgently",
        "expected_urgency": "high",
        "expected_domain": "health"
    },
    {
        "query": "Fraud alert on my account, money being withdrawn",
        "expected_urgency": "high",
        "expected_domain": "payments"
    },
    {
        "query": "Lost access to account after unauthorized login",
        "expected_urgency": "high",
        "expected_domain": "account"
    },
    {
        "query": "Critical error: Cannot access my account balance",
        "expected_urgency": "high",
        "expected_domain": "account"
    },
    {
        "query": "Emergency: Card blocked and need immediate unblock",
        "expected_urgency": "high",
        "expected_domain": "account"
    },
    {
        "query": "Urgent: Wrong amount charged for hospital bill",
        "expected_urgency": "high",
        "expected_domain": "health"
    },
    {
        "query": "Account locked after multiple failed login attempts",
        "expected_urgency": "high",
        "expected_domain": "account"
    },
    {
        "query": "Suspicious activity detected, need to freeze account",
        "expected_urgency": "high",
        "expected_domain": "account"
    },
    
    # ========== MEDIUM URGENCY QUERIES (Priority = 2) ==========
    {
        "query": "Unable to reset my PIN",
        "expected_urgency": "medium",
        "expected_domain": "account"
    },
    {
        "query": "Payment is pending for 2 days",
        "expected_urgency": "medium",
        "expected_domain": "payments"
    },
    {
        "query": "Not able to receive OTP for login",
        "expected_urgency": "medium",
        "expected_domain": "account"
    },
    {
        "query": "Transaction failed but money not refunded",
        "expected_urgency": "medium",
        "expected_domain": "payments"
    },
    {
        "query": "Forgot my account password, need to reset",
        "expected_urgency": "medium",
        "expected_domain": "account"
    },
    {
        "query": "Error while making UPI payment",
        "expected_urgency": "medium",
        "expected_domain": "payments"
    },
    {
        "query": "Unable to update my mobile number",
        "expected_urgency": "medium",
        "expected_domain": "account"
    },
    {
        "query": "Refund not received for cancelled transaction",
        "expected_urgency": "medium",
        "expected_domain": "payments"
    },
    {
        "query": "Cannot download my account statement",
        "expected_urgency": "medium",
        "expected_domain": "account"
    },
    {
        "query": "Health insurance claim status not updating",
        "expected_urgency": "medium",
        "expected_domain": "health"
    },
    {
        "query": "Need to update email address for notifications",
        "expected_urgency": "medium",
        "expected_domain": "account"
    },
    
    # ========== LOW URGENCY QUERIES (Priority = 1) ==========
    {
        "query": "What are the benefits of UPI payments?",
        "expected_urgency": "low",
        "expected_domain": "payments"
    },
    {
        "query": "How does health insurance work?",
        "expected_urgency": "low",
        "expected_domain": "health"
    },
    {
        "query": "Explain the account opening process",
        "expected_urgency": "low",
        "expected_domain": "account"
    },
    {
        "query": "What is the daily transaction limit?",
        "expected_urgency": "low",
        "expected_domain": "payments"
    },
    {
        "query": "How to link bank account with UPI?",
        "expected_urgency": "low",
        "expected_domain": "payments"
    },
    {
        "query": "Information about health checkup packages",
        "expected_urgency": "low",
        "expected_domain": "health"
    },
    {
        "query": "Guide to online banking features",
        "expected_urgency": "low",
        "expected_domain": "account"
    },
    {
        "query": "What are the different types of savings accounts?",
        "expected_urgency": "low",
        "expected_domain": "account"
    },
    {
        "query": "How to set up automatic bill payments?",
        "expected_urgency": "low",
        "expected_domain": "payments"
    },
    {
        "query": "Explain the cashback rewards program",
        "expected_urgency": "low",
        "expected_domain": "payments"
    },
    {
        "query": "What documents are needed for health insurance?",
        "expected_urgency": "low",
        "expected_domain": "health"
    },
    {
        "query": "How to enable two-factor authentication?",
        "expected_urgency": "low",
        "expected_domain": "account"
    }
]

def get_test_queries():
    """Return all test queries"""
    return TEST_QUERIES

def get_queries_by_urgency(urgency: str):
    """Get test queries filtered by urgency level"""
    return [q for q in TEST_QUERIES if q['expected_urgency'] == urgency]

def get_query_count():
    """Get total number of test queries"""
    return len(TEST_QUERIES)

def get_urgency_distribution():
    """Get count of queries by urgency level"""
    return {
        'high': len([q for q in TEST_QUERIES if q['expected_urgency'] == 'high']),
        'medium': len([q for q in TEST_QUERIES if q['expected_urgency'] == 'medium']),
        'low': len([q for q in TEST_QUERIES if q['expected_urgency'] == 'low'])
    }
