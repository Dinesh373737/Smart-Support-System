import ollama


def llm_generate(
    query: str,
    max_words: int = 50,
    concise: bool = True
) -> str:
    """
    Generate a clean, bounded LLM response.

    Args:
        query (str): User query
        max_words (int): Maximum words allowed in final answer
        concise (bool): Whether to enforce concise response

    Returns:
        str: Final processed LLM response
    """

    # ----- SYSTEM PROMPT -----
    if concise:
        system_prompt = (
            "You are a customer support assistant. "
            "Answer concisely in 2 to 3 complete sentences. "
            "Do not use bullet points. "
            "Do not include greetings, signatures, or extra explanations. "
            "Only provide factual and safe information."
        )
    else:
        system_prompt = (
            "You are a customer support assistant. "
            "Provide a clear and helpful explanation using complete sentences. "
            "Do not include greetings or signatures."
        )

    # ----- LLM CALL -----
    response = ollama.chat(
        model="mistral",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ],
        options={
            # Allow buffer so the model finishes sentences
            "num_predict": max_words * 2,
            "temperature": 0.2,
            "top_p": 0.9
        }
    )

    text = response["message"]["content"].strip()

    # ----- HARD WORD LIMIT (SAFE CUT) -----
    words = text.split()

    if len(words) > max_words:
        text = " ".join(words[:max_words])

        # Ensure sentence ends cleanly
        if not text.endswith((".", "!", "?")):
            text += "."

    return text


def llm_generate_with_faq(
    query: str,
    faq_answer: str,
    max_words: int = 50
) -> str:
    """
    Generate LLM response strictly grounded in FAQ content.

    Args:
        query (str): User query
        faq_answer (str): Retrieved FAQ answer
        max_words (int): Maximum words allowed

    Returns:
        str: Grounded LLM response
    """

    system_prompt = (
        "You are a customer support assistant. "
        "Answer ONLY using the information provided below. "
        "Do not add new advice, guarantees, or extra details. "
        "Use complete sentences only.\n\n"
        "FAQ Answer:\n"
        f"{faq_answer}"
    )

    response = ollama.chat(
        model="mistral",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ],
        options={
            "num_predict": max_words * 2,
            "temperature": 0.1
        }
    )

    text = response["message"]["content"].strip()

    words = text.split()
    if len(words) > max_words:
        text = " ".join(words[:max_words])
        if not text.endswith((".", "!", "?")):
            text += "."

    return text
