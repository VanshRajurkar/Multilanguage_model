from src.context_manager import build_context, context_stats


def main():

    print("=" * 60)
    print("CONTEXT MANAGER TEST")
    print("=" * 60)

    results = [
        {
            "score": 0.80,
            "source": "test.docx",
            "page": None,
            "text": "Dharma can mean duty, ethical conduct, righteousness."
        },
        {
            "score": 0.70,
            "source": "test.docx",
            "page": None,
            "text": "धर्म का अर्थ कर्तव्य, नैतिक आचरण और सदाचार हो सकता है।"
        },
        {
            "score": 0.20,
            "source": "test.docx",
            "page": None,
            "text": "This result should be removed."
        }
    ]

    context = build_context(
        results,
        min_score=0.35,
        max_chunks=4,
        max_chars=2000
    )

    print()
    print("GENERATED CONTEXT")
    print("-" * 60)
    print(context)

    print()
    print("CONTEXT STATS")
    print("-" * 60)

    stats = context_stats(context)

    print("Characters:", stats["characters"])
    print("Words:", stats["words"])
    print("Estimated tokens:", stats["estimated_tokens"])

    print()
    print("=" * 60)
    print("CONTEXT MANAGER WORKING")
    print("=" * 60)


if __name__ == "__main__":
    main()