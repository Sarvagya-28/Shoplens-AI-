from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from backend.app.config import settings
from backend.app.ml.embeddings import create_embedder
from backend.app.ml.index import ProductIndex, load_or_build_index
from backend.app.ml.products import product_image_path
from backend.app.ml.vector_math import weighted_average


def precision_at_k(relevant: list[bool], k: int) -> float:
    window = relevant[:k]
    return sum(window) / max(len(window), 1)


def recall_at_k(relevant: list[bool], total_relevant: int, k: int) -> float:
    if total_relevant == 0:
        return 0.0
    return sum(relevant[:k]) / total_relevant


def average_precision(relevant: list[bool], k: int) -> float:
    score = 0.0
    hits = 0
    for rank, is_relevant in enumerate(relevant[:k], start=1):
        if is_relevant:
            hits += 1
            score += hits / rank
    return score / max(hits, 1)


def evaluate(index: ProductIndex, embedder, data_dir: Path, mode: str, k: int) -> dict[str, float]:
    precisions: list[float] = []
    recalls: list[float] = []
    aps: list[float] = []

    for product in index.products:
        total_relevant = sum(
            1
            for candidate in index.products
            if candidate.category == product.category and candidate.id != product.id
        )
        if total_relevant == 0:
            continue

        if mode == "text":
            query_vector = embedder.embed_texts([product.text_for_embedding()])[0]
            hits = index.search_text(query_vector, k + 1)
        elif mode == "image":
            query_vector = embedder.embed_images([product_image_path(product, data_dir)])[0]
            hits = index.search_image(query_vector, k + 1)
        elif mode == "hybrid":
            text_vector = embedder.embed_texts([product.text_for_embedding()])[0]
            image_vector = embedder.embed_images([product_image_path(product, data_dir)])[0]
            query_vector = weighted_average([image_vector, text_vector], [0.55, 0.45])
            hits = index.search_hybrid(query_vector, k + 1)
        else:
            raise ValueError(f"Unknown mode: {mode}")

        filtered = [hit for hit in hits if hit.product.id != product.id][:k]
        relevant = [hit.product.category == product.category for hit in filtered]
        precisions.append(precision_at_k(relevant, k))
        recalls.append(recall_at_k(relevant, total_relevant, k))
        aps.append(average_precision(relevant, k))

    return {
        "precision_at_k": float(np.mean(precisions)) if precisions else 0.0,
        "recall_at_k": float(np.mean(recalls)) if recalls else 0.0,
        "map_at_k": float(np.mean(aps)) if aps else 0.0,
        "queries": float(len(precisions)),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate ShopLens AI retrieval quality.")
    parser.add_argument("--products", type=Path, default=settings.products_path)
    parser.add_argument("--index-dir", type=Path, default=settings.index_dir)
    parser.add_argument("--data-dir", type=Path, default=settings.data_dir)
    parser.add_argument("--embedder", default=settings.embedder_backend)
    parser.add_argument("--k", type=int, default=5)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    embedder = create_embedder(args.embedder)
    index = load_or_build_index(args.products, args.index_dir, args.data_dir, embedder)
    print(f"Embedder: {embedder.name}")
    print(f"Index: {index.index_backend}")
    for mode in ["text", "image", "hybrid"]:
        metrics = evaluate(index, embedder, args.data_dir, mode, args.k)
        print(
            f"{mode:>6} | P@{args.k}: {metrics['precision_at_k']:.3f} | "
            f"R@{args.k}: {metrics['recall_at_k']:.3f} | "
            f"mAP@{args.k}: {metrics['map_at_k']:.3f} | "
            f"queries: {int(metrics['queries'])}"
        )


if __name__ == "__main__":
    main()

