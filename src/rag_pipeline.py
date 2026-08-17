import requests

from src.embeddings import MultilingualEmbedder
from src.vector_store import VectorStore
from src.context_manager import build_context


OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "qwen2.5:3b"


def ask_qwen(prompt):
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_gpu": 0
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=300
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Ollama error {response.status_code}: {response.text}"
        )

    data = response.json()

    return data["response"].strip()


def answer_question(question, language=None):

    print("Loading embedding model...")
    embedder = MultilingualEmbedder()

    print("Loading FAISS index...")
    store = VectorStore()
    store.load()

    print("Searching document...")
    results = store.search(
        question,
        embedder,
        top_k=5
    )

    print("Building context...")
    context = build_context(
        results,
        max_chars=3000,
        max_chunks=5
    )

    language_instruction = ""

    if language:
        language_instruction = f"""
Answer ONLY in this language:
{language}
"""

    prompt = f"""
You are a multilingual document question-answering assistant.

Use the document context to answer the question.

RULES:
1. Prefer the information in the document.
2. Do not invent information.
3. Give a short, clear answer.
4. If the document contains the answer, use it.
5. If the document does not contain the answer, say that the
   information is not available in the uploaded document.
6. {language_instruction}

DOCUMENT CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""

    print("Sending request to Qwen...")

    answer = ask_qwen(prompt)

    return {
        "question": question,
        "answer": answer,
        "results": results,
        "context": context
    }