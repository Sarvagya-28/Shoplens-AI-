from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from backend.app.config import settings
from backend.app.ml.embeddings import BaseEmbedder
from backend.app.ml.products import ProductRecord, load_products, product_image_path, save_products
from backend.app.ml.vector_math import normalize, weighted_average


@dataclass
class SearchHit:
    product: ProductRecord
    score: float
    rank: int


class VectorStore:
    def __init__(self, vectors: np.ndarray, index_path: Path | None = None) -> None:
        self.vectors = normalize(vectors)
        self.index_backend = "numpy"
        self.index = None

        try:
            import faiss

            if index_path and index_path.exists():
                self.index = faiss.read_index(str(index_path))
            else:
                self.index = faiss.IndexFlatIP(self.vectors.shape[1])
                self.index.add(self.vectors)
            self.index_backend = "faiss.IndexFlatIP"
        except Exception:
            self.index = None

    def search(self, query_vector: np.ndarray, top_k: int) -> list[tuple[int, float]]:
        query = normalize(query_vector).reshape(1, -1).astype(np.float32)
        if self.index is not None:
            scores, ids = self.index.search(query, top_k)
            return [
                (int(idx), float(score))
                for idx, score in zip(ids[0], scores[0])
                if int(idx) >= 0
            ]

        scores = self.vectors @ query[0]
        best = np.argsort(-scores)[:top_k]
        return [(int(idx), float(scores[idx])) for idx in best]

    def save_faiss(self, path: Path) -> None:
        if self.index is None:
            return
        try:
            import faiss

            path.parent.mkdir(parents=True, exist_ok=True)
            faiss.write_index(self.index, str(path))
        except Exception:
            return


class ProductIndex:
    def __init__(
        self,
        products: list[ProductRecord],
        text_vectors: np.ndarray,
        image_vectors: np.ndarray,
        hybrid_vectors: np.ndarray,
        index_dir: Path,
        embedder_name: str,
    ) -> None:
        self.products = products
        self.index_dir = index_dir
        self.embedder_name = embedder_name
        self.text_vectors = normalize(text_vectors)
        self.image_vectors = normalize(image_vectors)
        self.hybrid_vectors = normalize(hybrid_vectors)
        self.text_store = VectorStore(self.text_vectors, index_dir / "text.faiss")
        self.image_store = VectorStore(self.image_vectors, index_dir / "image.faiss")
        self.hybrid_store = VectorStore(self.hybrid_vectors, index_dir / "hybrid.faiss")

    @property
    def index_backend(self) -> str:
        backends = {
            self.text_store.index_backend,
            self.image_store.index_backend,
            self.hybrid_store.index_backend,
        }
        if len(backends) == 1:
            return next(iter(backends))
        return "+".join(sorted(backends))

    @classmethod
    def build(
        cls,
        products: list[ProductRecord],
        embedder: BaseEmbedder,
        data_dir: Path,
        index_dir: Path,
        hybrid_image_weight: float = 0.5,
    ) -> "ProductIndex":
        texts = [product.text_for_embedding() for product in products]
        image_paths = [product_image_path(product, data_dir) for product in products]

        text_vectors = embedder.embed_texts(texts)
        image_vectors = embedder.embed_images(image_paths)
        hybrid_vectors = np.vstack(
            [
                weighted_average(
                    [image_vector, text_vector],
                    [hybrid_image_weight, 1.0 - hybrid_image_weight],
                )
                for image_vector, text_vector in zip(image_vectors, text_vectors)
            ]
        )

        index = cls(products, text_vectors, image_vectors, hybrid_vectors, index_dir, embedder.name)
        index.save()
        return index

    @classmethod
    def load(cls, index_dir: Path) -> "ProductIndex":
        products = load_products(index_dir / "products.json")
        metadata = json.loads((index_dir / "metadata.json").read_text(encoding="utf-8"))
        return cls(
            products=products,
            text_vectors=np.load(index_dir / "text_vectors.npy"),
            image_vectors=np.load(index_dir / "image_vectors.npy"),
            hybrid_vectors=np.load(index_dir / "hybrid_vectors.npy"),
            index_dir=index_dir,
            embedder_name=str(metadata.get("embedder", "unknown")),
        )

    def save(self) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        save_products(self.products, self.index_dir / "products.json")
        np.save(self.index_dir / "text_vectors.npy", self.text_vectors)
        np.save(self.index_dir / "image_vectors.npy", self.image_vectors)
        np.save(self.index_dir / "hybrid_vectors.npy", self.hybrid_vectors)
        metadata = {
            "embedder": self.embedder_name,
            "dimension": int(self.text_vectors.shape[1]),
            "count": len(self.products),
        }
        (self.index_dir / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        self.text_store.save_faiss(self.index_dir / "text.faiss")
        self.image_store.save_faiss(self.index_dir / "image.faiss")
        self.hybrid_store.save_faiss(self.index_dir / "hybrid.faiss")

    def search_text(self, query_vector: np.ndarray, top_k: int) -> list[SearchHit]:
        return self._hits(self.text_store.search(query_vector, top_k))

    def search_image(self, query_vector: np.ndarray, top_k: int) -> list[SearchHit]:
        return self._hits(self.image_store.search(query_vector, top_k))

    def search_hybrid(self, query_vector: np.ndarray, top_k: int) -> list[SearchHit]:
        return self._hits(self.hybrid_store.search(query_vector, top_k))

    def get_product(self, product_id: str) -> ProductRecord | None:
        return next((product for product in self.products if product.id == product_id), None)

    def _hits(self, ranked: list[tuple[int, float]]) -> list[SearchHit]:
        return [
            SearchHit(product=self.products[index], score=score, rank=rank)
            for rank, (index, score) in enumerate(ranked, start=1)
        ]


def index_is_ready(index_dir: Path) -> bool:
    required = [
        "products.json",
        "metadata.json",
        "text_vectors.npy",
        "image_vectors.npy",
        "hybrid_vectors.npy",
    ]
    return all((index_dir / file_name).exists() for file_name in required)


def load_or_build_index(
    products_path: Path,
    index_dir: Path,
    data_dir: Path,
    embedder: BaseEmbedder,
) -> ProductIndex:
    if index_is_ready(index_dir):
        return ProductIndex.load(index_dir)

    if not products_path.exists():
        from backend.app.ml.preprocess import create_demo_dataset

        create_demo_dataset(products_path, data_dir)

    products = load_products(products_path)
    return ProductIndex.build(products, embedder, data_dir, index_dir)


def default_index(embedder: BaseEmbedder) -> ProductIndex:
    return load_or_build_index(settings.products_path, settings.index_dir, settings.data_dir, embedder)

