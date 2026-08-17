from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class MultilingualEmbedder:

    def __init__(self):
        print("Loading multilingual embedding model...")

        self.model = SentenceTransformer(MODEL_NAME)

        print("Embedding model loaded.")

    def encode(self, texts):
        return self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )

    def encode_one(self, text):
        return self.model.encode(
            [text],
            normalize_embeddings=True,
            show_progress_bar=False
        )[0]


# Backward-compatible name used by the RAG pipeline
EmbeddingModel = MultilingualEmbedder