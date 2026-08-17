import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:3b"

payload = {
    "model": MODEL,
    "prompt": "What is dharma? Answer briefly.",
    "stream": False
}

response = requests.post(
    OLLAMA_URL,
    json=payload,
    timeout=120
)

response.raise_for_status()

data = response.json()

print("=" * 60)
print("OLLAMA + QWEN TEST")
print("=" * 60)
print()
print(data["response"])
print()
print("=" * 60)