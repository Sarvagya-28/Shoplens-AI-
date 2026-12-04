from __future__ import annotations

import hashlib
import math
import re
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image

from backend.app.ml.vector_math import normalize


ImageInput = str | Path | Image.Image

COLOR_PALETTE = {
    "white": (0.95, 0.95, 0.90),
    "black": (0.04, 0.04, 0.05),
    "gray": (0.45, 0.47, 0.50),
    "red": (0.82, 0.12, 0.12),
    "orange": (0.92, 0.45, 0.12),
    "yellow": (0.95, 0.78, 0.14),
    "green": (0.12, 0.55, 0.28),
    "blue": (0.08, 0.28, 0.75),
    "purple": (0.45, 0.20, 0.68),
    "pink": (0.94, 0.42, 0.62),
    "brown": (0.42, 0.23, 0.12),
    "beige": (0.75, 0.62, 0.42),
}


class BaseEmbedder(ABC):
    name: str

    @abstractmethod
    def embed_texts(self, texts: list[str]) -> np.ndarray:
        raise NotImplementedError

    @abstractmethod
    def embed_images(self, images: list[ImageInput]) -> np.ndarray:
        raise NotImplementedError


class FallbackMultimodalEmbedder(BaseEmbedder):
    """Offline deterministic embedder used when CLIP dependencies are unavailable.

    It keeps text and image vectors in the same dimensionality and is useful for
    demos, tests, and CI. Install OpenCLIP or Transformers for true CLIP features.
    """

    name = "fallback-hashed-multimodal"

    def __init__(self, dim: int = 384) -> None:
        self.dim = dim
        self._visual_feature_dim = 16 * 16 + 3 + len(COLOR_PALETTE) + 5
        self._visual_projection = self._projection_matrix(self._visual_feature_dim, dim)

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        vectors = [self._text_vector(text) for text in texts]
        return normalize(np.vstack(vectors))

    def embed_images(self, images: list[ImageInput]) -> np.ndarray:
        vectors = [self._image_vector(image) for image in images]
        return normalize(np.vstack(vectors))

    def _text_vector(self, text: str) -> np.ndarray:
        tokens = normalize_tokens(text)
        vector = np.zeros(self.dim, dtype=np.float32)

        for token in tokens:
            vector += self._token_vector(token)
        for left, right in zip(tokens, tokens[1:]):
            vector += 0.65 * self._token_vector(f"{left}_{right}")

        if not tokens:
            vector += self._token_vector("unknown")
        return normalize(vector)

    def _image_vector(self, image: ImageInput) -> np.ndarray:
        source_name = Path(image).stem if isinstance(image, (str, Path)) else ""
        pil = load_image(image)
        resized = pil.resize((64, 64)).convert("RGB")
        pixels = np.asarray(resized, dtype=np.float32) / 255.0

        visual_features = foreground_features(pixels)
        visual = visual_features @ self._visual_projection

        color_name = closest_color_name(visual_features[16 * 16 : 16 * 16 + 3])
        semantic = self._token_vector(color_name)

        if source_name:
            semantic += 0.5 * self._text_vector(source_name.replace("-", " ").replace("_", " "))

        return normalize(0.74 * visual + 0.26 * semantic)

    def _token_vector(self, token: str) -> np.ndarray:
        seed = int.from_bytes(hashlib.sha256(token.encode("utf-8")).digest()[:8], "little")
        rng = np.random.default_rng(seed)
        return rng.normal(0, 1, self.dim).astype(np.float32)

    @staticmethod
    def _projection_matrix(input_dim: int, output_dim: int) -> np.ndarray:
        seed = int.from_bytes(hashlib.sha256(b"shoplens-visual-projection").digest()[:8], "little")
        rng = np.random.default_rng(seed)
        matrix = rng.normal(0, 1 / math.sqrt(input_dim), (input_dim, output_dim)).astype(np.float32)
        return matrix


class OpenCLIPEmbedder(BaseEmbedder):
    name = "openclip-ViT-B-32"

    def __init__(
        self,
        model_name: str = "ViT-B-32",
        pretrained: str = "laion2b_s34b_b79k",
        device: str | None = None,
    ) -> None:
        import torch
        import open_clip

        self.torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model, _, self.preprocess = open_clip.create_model_and_transforms(
            model_name,
            pretrained=pretrained,
            device=self.device,
        )
        self.tokenizer = open_clip.get_tokenizer(model_name)
        self.model.eval()
        self.name = f"openclip-{model_name}-{pretrained}"

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        with self.torch.no_grad():
            tokens = self.tokenizer(texts).to(self.device)
            features = self.model.encode_text(tokens)
            features = features / features.norm(dim=-1, keepdim=True)
        return features.cpu().numpy().astype(np.float32)

    def embed_images(self, images: list[ImageInput]) -> np.ndarray:
        loaded = [self.preprocess(load_image(image)).unsqueeze(0) for image in images]
        batch = self.torch.cat(loaded).to(self.device)
        with self.torch.no_grad():
            features = self.model.encode_image(batch)
            features = features / features.norm(dim=-1, keepdim=True)
        return features.cpu().numpy().astype(np.float32)


class HuggingFaceCLIPEmbedder(BaseEmbedder):
    name = "huggingface-openai-clip-vit-base-patch32"

    def __init__(self, model_name: str = "openai/clip-vit-base-patch32", device: str | None = None) -> None:
        import torch
        from transformers import CLIPModel, CLIPProcessor

        self.torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = CLIPModel.from_pretrained(model_name).to(self.device)
        self.processor = CLIPProcessor.from_pretrained(model_name)
        self.model.eval()
        self.name = f"huggingface-{model_name}"

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        inputs = self.processor(text=texts, return_tensors="pt", padding=True, truncation=True).to(self.device)
        with self.torch.no_grad():
            features = self.model.get_text_features(**inputs)
            features = features / features.norm(dim=-1, keepdim=True)
        return features.cpu().numpy().astype(np.float32)

    def embed_images(self, images: list[ImageInput]) -> np.ndarray:
        pil_images = [load_image(image) for image in images]
        inputs = self.processor(images=pil_images, return_tensors="pt").to(self.device)
        with self.torch.no_grad():
            features = self.model.get_image_features(**inputs)
            features = features / features.norm(dim=-1, keepdim=True)
        return features.cpu().numpy().astype(np.float32)


def create_embedder(backend: str = "fallback") -> BaseEmbedder:
    normalized = backend.lower().strip()
    if normalized in {"fallback", "demo", "offline"}:
        return FallbackMultimodalEmbedder()

    if normalized in {"openclip", "open_clip", "auto"}:
        try:
            return OpenCLIPEmbedder()
        except Exception as exc:
            if normalized != "auto":
                raise RuntimeError(f"Failed to initialize OpenCLIP embedder: {exc}") from exc

    if normalized in {"hf", "hf_clip", "huggingface", "transformers", "auto"}:
        try:
            return HuggingFaceCLIPEmbedder()
        except Exception as exc:
            if normalized != "auto":
                raise RuntimeError(f"Failed to initialize HuggingFace CLIP embedder: {exc}") from exc

    return FallbackMultimodalEmbedder()


def load_image(image: ImageInput) -> Image.Image:
    if isinstance(image, Image.Image):
        return image.convert("RGB")
    return Image.open(image).convert("RGB")


def normalize_tokens(text: str) -> list[str]:
    aliases = {
        "sneakers": "shoe",
        "sneaker": "shoe",
        "shoes": "shoe",
        "trainers": "shoe",
        "tees": "shirt",
        "tshirt": "shirt",
        "t-shirt": "shirt",
        "handbags": "bag",
        "handbag": "bag",
        "bags": "bag",
        "dresses": "dress",
        "jackets": "jacket",
        "denims": "denim",
        "trousers": "pants",
        "sunglass": "sunglasses",
    }
    raw_tokens = re.findall(r"[a-zA-Z0-9\-]+", text.lower())
    return [aliases.get(token, token) for token in raw_tokens]


def closest_color_name(rgb: Iterable[float]) -> str:
    color = np.asarray(list(rgb), dtype=np.float32)
    distances = {
        name: float(np.linalg.norm(color - np.asarray(value, dtype=np.float32)))
        for name, value in COLOR_PALETTE.items()
    }
    return min(distances, key=distances.get)


def foreground_features(pixels: np.ndarray) -> np.ndarray:
    background = np.asarray([246, 246, 241], dtype=np.float32) / 255.0
    distance = np.linalg.norm(pixels - background, axis=2)
    mask = distance > 0.08

    if mask.sum() < 24:
        mask = np.ones(pixels.shape[:2], dtype=bool)

    mask_image = Image.fromarray((mask.astype(np.uint8) * 255), mode="L").resize((16, 16), Image.Resampling.BILINEAR)
    silhouette = np.asarray(mask_image, dtype=np.float32).reshape(-1) / 255.0

    foreground = pixels[mask]
    mean_rgb = foreground.mean(axis=0)
    color_hist = color_histogram(mean_rgb)

    ys, xs = np.where(mask)
    area = np.asarray([mask.mean()], dtype=np.float32)
    width = np.asarray([(xs.max() - xs.min() + 1) / pixels.shape[1]], dtype=np.float32)
    height = np.asarray([(ys.max() - ys.min() + 1) / pixels.shape[0]], dtype=np.float32)
    center_x = np.asarray([xs.mean() / pixels.shape[1]], dtype=np.float32)
    center_y = np.asarray([ys.mean() / pixels.shape[0]], dtype=np.float32)

    return np.concatenate(
        [
            silhouette,
            mean_rgb.astype(np.float32),
            color_hist,
            area,
            width,
            height,
            center_x,
            center_y,
        ]
    ).astype(np.float32)


def color_histogram(rgb: np.ndarray) -> np.ndarray:
    color = np.asarray(rgb, dtype=np.float32)
    palette = np.asarray(list(COLOR_PALETTE.values()), dtype=np.float32)
    distances = np.linalg.norm(palette - color, axis=1)
    weights = np.exp(-8.0 * distances)
    total = float(weights.sum())
    if total <= 0:
        return np.zeros(len(COLOR_PALETTE), dtype=np.float32)
    return (weights / total).astype(np.float32)
