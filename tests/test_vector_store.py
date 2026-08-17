from src.document_loader import load_document
from src.chunker import create_chunks
from src.embeddings import MultilingualEmbedder
from src.vector_store import VectorStore


DOCUMENT = "data/documents/multilingual_rag_test_documents.docx"


print("=" * 60)
print("FAISS VECTOR STORE TEST")
print("=" * 60)


print()
print("1. Loading document...")

pages = load_document(DOCUMENT)

print("Loaded sections:", len(pages))


print()
print("2. Creating chunks...")

chunks = create_chunks(
    pages,
    "multilingual_rag_test_documents.docx"
)

print("Created chunks:", len(chunks))


print()
print("3. Loading embedding model...")

embedder = MultilingualEmbedder()


print()
print("4. Building FAISS index...")

store = VectorStore()

store.build(
    chunks,
    embedder
)

print("FAISS index built.")


print()
print("5. Saving index...")

store.save()

print("Index saved.")


print()
print("6. Testing search...")

questions = [
    "What does dharma mean?",
    "धर्म का अर्थ क्या है?",
    "धर्माचा अर्थ काय आहे?"
]


for question in questions:

    print()
    print("-" * 60)
    print("QUESTION:", question)

    results = store.search(
        question,
        embedder,
        top_k=3
    )

    for result in results:

        print()
        print("Score:", round(result["score"], 4))
        print("Source:", result["source"])
        print("Page:", result["page"])
        print("Text:", result["text"][:300])


print()
print("=" * 60)
print("FAISS VECTOR STORE WORKING")
print("=" * 60)