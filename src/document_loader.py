from pathlib import Path
from pypdf import PdfReader
from docx import Document


def load_pdf(path):
    reader = PdfReader(str(path))
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "text": text,
                "page": page_number
            })

    return pages


def load_docx(path):
    document = Document(str(path))

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    )

    return [{
        "text": text,
        "page": None
    }]


def load_txt(path):
    text = Path(path).read_text(
        encoding="utf-8",
        errors="ignore"
    )

    return [{
        "text": text,
        "page": None
    }]


def load_document(path):
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":
        return load_pdf(path)

    elif extension == ".docx":
        return load_docx(path)

    elif extension == ".txt":
        return load_txt(path)

    else:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            f"Supported types: PDF, DOCX, TXT"
        )