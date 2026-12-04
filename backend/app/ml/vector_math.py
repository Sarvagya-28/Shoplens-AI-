from __future__ import annotations

import numpy as np


def normalize(vectors: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """L2-normalize a vector or matrix for cosine similarity via inner product."""
    arr = np.asarray(vectors, dtype=np.float32)
    if arr.ndim == 1:
        norm = float(np.linalg.norm(arr))
        return arr / max(norm, eps)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    return arr / np.maximum(norms, eps)


def weighted_average(vectors: list[np.ndarray], weights: list[float]) -> np.ndarray:
    if len(vectors) != len(weights):
        raise ValueError("vectors and weights must have the same length")
    total = np.zeros_like(vectors[0], dtype=np.float32)
    for vector, weight in zip(vectors, weights):
        total += np.asarray(vector, dtype=np.float32) * float(weight)
    return normalize(total)

