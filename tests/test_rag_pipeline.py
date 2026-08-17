from src.rag_pipeline import answer_question


print("=" * 60)
print("RAG PIPELINE TEST")
print("=" * 60)


questions = [
    "What does dharma mean?",
    "धर्म का अर्थ क्या है?",
    "धर्माचा अर्थ काय आहे?"
]


for question in questions:

    print()
    print("-" * 60)
    print("QUESTION:", question)
    print("-" * 60)

    result = answer_question(question)

    print()
    print("ANSWER:")
    print(result["answer"])

    print()
    print("RETRIEVED SOURCES:")

    for item in result["results"]:

        print(
            "Score:",
            round(item["score"], 4),
            "| Source:",
            item["source"],
            "| Page:",
            item["page"]
        )

print()
print("=" * 60)
print("RAG PIPELINE TEST COMPLETE")
print("=" * 60)