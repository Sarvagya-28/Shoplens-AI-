from __future__ import annotations

import time
from io import BytesIO

from PIL import Image

from backend.app.config import settings
from backend.app.ml.embeddings import create_embedder
from backend.app.ml.index import ProductIndex, SearchHit, default_index
from backend.app.ml.products import ProductRecord
from backend.app.ml.vector_math import weighted_average
from backend.app.models.schemas import Product, SearchResponse, SearchResult


class SearchService:
    def __init__(self) -> None:
        self.embedder = create_embedder(settings.embedder_backend)
        self.index: ProductIndex = default_index(self.embedder)

    def list_products(self) -> list[Product]:
        return [self._api_product(product) for product in self.index.products]

    def get_product(self, product_id: str) -> Product | None:
        product = self.index.get_product(product_id)
        if product is None:
            return None
        return self._api_product(product)

    def search_text(self, query: str, top_k: int) -> SearchResponse:
        started = time.perf_counter()
        query_vector = self.embedder.embed_texts([query])[0]
        hits = self.index.search_text(query_vector, top_k)
        return self._response("text", query, top_k, started, hits)

    def search_image(self, image_bytes: bytes, top_k: int) -> SearchResponse:
        started = time.perf_counter()
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
        query_vector = self.embedder.embed_images([image])[0]
        hits = self.index.search_image(query_vector, top_k)
        return self._response("image", None, top_k, started, hits)

    def search_hybrid(
        self,
        text: str,
        image_bytes: bytes,
        top_k: int,
        image_weight: float,
    ) -> SearchResponse:
        started = time.perf_counter()
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
        text_vector = self.embedder.embed_texts([text])[0]
        image_vector = self.embedder.embed_images([image])[0]
        query_vector = weighted_average(
            [image_vector, text_vector],
            [image_weight, 1.0 - image_weight],
        )
        hits = self.index.search_hybrid(query_vector, top_k)
        return self._response("hybrid", text, top_k, started, hits)

    def _response(
        self,
        mode: str,
        query: str | None,
        top_k: int,
        started: float,
        hits: list[SearchHit],
    ) -> SearchResponse:
        latency_ms = (time.perf_counter() - started) * 1000
        return SearchResponse(
            mode=mode,
            query=query,
            top_k=top_k,
            latency_ms=round(latency_ms, 2),
            embedder=self.embedder.name,
            index_backend=self.index.index_backend,
            results=[
                SearchResult(
                    product=self._api_product(hit.product),
                    score=round(hit.score, 5),
                    rank=hit.rank,
                )
                for hit in hits
            ],
        )

    @staticmethod
    def _api_product(product: ProductRecord) -> Product:
        return Product(
            id=product.id,
            title=product.title,
            category=product.category,
            image_path=product.image_path,
            image_url=f"/media/{product.image_path}",
            price=product.price,
            brand=product.brand,
            description=product.description,
            tags=product.tags,
        )


_service: SearchService | None = None


def get_search_service() -> SearchService:
    global _service
    if _service is None:
        _service = SearchService()
    return _service

