from src.document_loader import load_document
from src.chunker import create_chunks


document_path = "data/documents/multilingual_rag_test_documents.docx"

pages = load_document(document_path)

chunks = create_chunks(
    pages,
    "multilingual_rag_test_documents.docx"
)

print("=" * 60)
print("CHUNKING TEST")
print("=" * 60)

print("Total chunks:", len(chunks))

for chunk in chunks[:10]:

    print()
    print("-" * 60)
    print("Chunk ID:", chunk["chunk_id"])
    print("Source:", chunk["source"])
    print("Page:", chunk["page"])
    print("Characters:", len(chunk["text"]))
    print("Text:")
    print(chunk["text"][:500])

print()
print("=" * 60)
print("CHUNKING WORKING")
print("=" * 60)