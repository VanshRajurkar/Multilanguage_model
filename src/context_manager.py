def build_context(
    results,
    min_score=0.35,
    max_chunks=4,
    max_chars=5000
):
    """
    Build a safe context for the local LLM.
    """

    selected = []
    seen_text = set()
    total_chars = 0

    for result in results:

        score = float(result.get("score", 0))

        if score < min_score:
            continue

        text = result.get("text", "").strip()

        if not text:
            continue

        normalized = " ".join(text.split()).lower()

        if normalized in seen_text:
            continue

        seen_text.add(normalized)

        remaining = max_chars - total_chars

        if remaining <= 0:
            break

        if len(text) > remaining:
            text = text[:remaining]

        selected.append({
            "score": score,
            "source": result.get("source", ""),
            "page": result.get("page"),
            "text": text
        })

        total_chars += len(text)

        if len(selected) >= max_chunks:
            break

    if not selected:
        return ""

    context_parts = []

    for i, item in enumerate(selected, start=1):

        source = item["source"]
        page = item["page"]
        text = item["text"]

        if page is not None:
            location = f"{source}, page {page}"
        else:
            location = source

        context_parts.append(
            f"[Context {i} | {location}]\n{text}"
        )

    return "\n\n".join(context_parts)


def context_stats(context):

    return {
        "characters": len(context),
        "words": len(context.split()),
        "estimated_tokens": max(1, len(context) // 4)
    }