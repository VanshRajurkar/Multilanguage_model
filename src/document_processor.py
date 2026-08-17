from pathlib import Path

from docx import Document
from pypdf import PdfReader

from src.chunker import create_chunks
from src.vector_store import VectorStore
from src.embeddings import MultilingualEmbedder


def extract_docx(path):
    document = Document(path)

    text = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(paragraph.text.strip())

    return "\n".join(text)


def extract_pdf(path):
    reader = PdfReader(path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "text": text,
                "page": page_number
            })

    return pages


def extract_txt(path):
    text = Path(path).read_text(
        encoding="utf-8",
        errors="ignore"
    )

    return text


def process_document(path):
    path = Path(path)

    extension = path.suffix.lower()

    if extension == ".docx":
        text = extract_docx(path)

        pages = [{
            "text": text,
            "page": None
        }]

    elif extension == ".pdf":
        pages = extract_pdf(path)

    elif extension == ".txt":
        text = extract_txt(path)

        pages = [{
            "text": text,
            "page": None
        }]

    else:
        raise ValueError(
            "Unsupported file type. "
            "Please upload PDF, DOCX, or TXT."
        )

    chunks = create_chunks(
        pages,
        path.name
    )

    if not chunks:
        raise ValueError(
            "No readable text was found in the document."
        )

    print(f"Created {len(chunks)} chunks.")

    print("Loading embedding model...")

    embedder = MultilingualEmbedder()

    print("Building FAISS index...")

    store = VectorStore()

    store.build(
        chunks,
        embedder
    )

    store.save()

    print("FAISS index saved.")

    return {
        "filename": path.name,
        "chunks": len(chunks)
    }