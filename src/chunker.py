import re


LANGUAGE_NAMES = [
    "English",
    "Hindi",
    "Marathi",
    "Sanskrit",
    "Bengali",
    "Gujarati",
    "Tamil",
    "Telugu",
    "Kannada",
    "Malayalam",
    "Punjabi",
    "Urdu",
]


def normalize_text(text):
    """Normalize whitespace without destroying Unicode text."""

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    lines = []

    for line in text.split("\n"):
        line = re.sub(r"[ \t]+", " ", line).strip()

        if line:
            lines.append(line)

    return "\n".join(lines)


def split_language_sections(text):
    """
    Split a multilingual document into language sections.

    Example:

    English
    English content...

    Hindi
    Hindi content...

    Marathi
    Marathi content...
    """

    text = normalize_text(text)

    if not text:
        return []


    # Create a pattern that detects language headings.
    language_pattern = "|".join(
        re.escape(language)
        for language in LANGUAGE_NAMES
    )

    pattern = re.compile(
        rf"(?im)^(?P<language>{language_pattern})\s*$"
    )

    matches = list(pattern.finditer(text))

    if not matches:
        return [
            {
                "language": "unknown",
                "text": text
            }
        ]


    sections = []

    # Text before first language heading.
    if matches[0].start() > 0:

        prefix = text[:matches[0].start()].strip()

        if prefix:
            sections.append({
                "language": "unknown",
                "text": prefix
            })


    for i, match in enumerate(matches):

        language = match.group("language").lower()

        start = match.end()

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(text)

        content = text[start:end].strip()

        if not content:
            continue


        # Stop factual content at Suggested Questions.
        suggested_match = re.search(
            r"(?i)\bSuggested Questions\b",
            content
        )

        if suggested_match:
            content = content[:suggested_match.start()].strip()


        if content:

            sections.append({
                "language": language,
                "text": content
            })


    return sections


def split_text(text, chunk_size=500, overlap=50):
    """
    Split text into smaller chunks.

    chunk_size and overlap are character-based.
    """

    text = normalize_text(text)

    if not text:
        return []


    chunks = []

    start = 0
    text_length = len(text)


    while start < text_length:

        end = min(
            start + chunk_size,
            text_length
        )


        # Try to end at a natural sentence boundary.
        if end < text_length:

            possible_breaks = [
                text.rfind("।", start, end),
                text.rfind(".", start, end),
                text.rfind("?", start, end),
                text.rfind("!", start, end),
                text.rfind(";", start, end),
                text.rfind("॥", start, end),
            ]

            best_break = max(possible_breaks)

            if best_break > start + chunk_size // 2:
                end = best_break + 1


        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)


        if end >= text_length:
            break


        start = max(
            end - overlap,
            start + 1
        )


    return chunks


def create_chunks(pages, source_name):

    all_chunks = []

    chunk_id = 0


    for page in pages:

        text = page["text"]
        page_number = page["page"]


        sections = split_language_sections(text)


        for section in sections:

            language = section["language"]
            section_text = section["text"]


            chunks = split_text(
                section_text
            )


            for chunk in chunks:

                all_chunks.append({

                    "chunk_id": chunk_id,

                    "text": chunk,

                    "source": source_name,

                    "page": page_number,

                    "language": language

                })

                chunk_id += 1


    return all_chunks