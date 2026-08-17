from src.embeddings import MultilingualEmbedder


print("=" * 60)
print("MULTILINGUAL EMBEDDING TEST")
print("=" * 60)

embedder = MultilingualEmbedder()

texts = [
    "What does dharma mean?",
    "धर्म का अर्थ क्या है?",
    "धर्माचा अर्थ काय आहे?",
    "धर्मः किमर्थं प्रयुज्यते?"
]

embeddings = embedder.encode(texts)

print()
print("Number of texts:", len(texts))
print("Embedding shape:", embeddings.shape)

print()
print("Embedding test successful.")

print("=" * 60)