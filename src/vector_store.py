from pathlib import Path
import json
import faiss
import numpy as np


class VectorStore:

    def __init__(self, index_path="data/index/index.faiss",
                 metadata_path="data/index/metadata.json"):

        self.index_path = Path(index_path)
        self.metadata_path = Path(metadata_path)

        self.index = None
        self.metadata = []

    def build(self, chunks, embedder):

        if not chunks:
            raise ValueError("No chunks available.")

        texts = [chunk["text"] for chunk in chunks]

        embeddings = embedder.encode(texts)

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

        self.metadata = chunks

    def save(self):

        if self.index is None:
            raise ValueError("Index has not been built.")

        self.index_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(
            self.index,
            str(self.index_path)
        )

        with open(
            self.metadata_path,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                self.metadata,
                f,
                ensure_ascii=False,
                indent=2
            )

    def load(self):

        if not self.index_path.exists():
            raise FileNotFoundError(
                f"FAISS index not found: {self.index_path}"
            )

        if not self.metadata_path.exists():
            raise FileNotFoundError(
                f"Metadata not found: {self.metadata_path}"
            )

        self.index = faiss.read_index(
            str(self.index_path)
        )

        with open(
            self.metadata_path,
            "r",
            encoding="utf-8"
        ) as f:

            self.metadata = json.load(f)

    def search(self, query, embedder, top_k=5):

        if self.index is None:
            raise ValueError("Index is not loaded.")

        query_embedding = embedder.encode_one(query)

        query_embedding = np.asarray(
            [query_embedding],
            dtype="float32"
        )

        scores, indices = self.index.search(
            query_embedding,
            min(top_k, self.index.ntotal)
        )

        results = []

        for score, index in zip(scores[0], indices[0]):

            if index < 0:
                continue

            result = dict(self.metadata[index])

            result["score"] = float(score)

            results.append(result)

        return results