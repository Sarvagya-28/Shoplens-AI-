from __future__ import annotations

from pydantic import BaseModel, Field


class Product(BaseModel):
    id: str
    title: str
    category: str
    image_url: str
    image_path: str
    price: float | None = None
    brand: str | None = None
    description: str | None = None
    tags: list[str] = Field(default_factory=list)


class SearchResult(BaseModel):
    product: Product
    score: float = Field(ge=-1.0, le=1.0)
    rank: int


class TextSearchRequest(BaseModel):
    query: str = Field(min_length=1, examples=["white running shoes"])
    top_k: int = Field(default=8, ge=1, le=50)


class SearchResponse(BaseModel):
    mode: str
    query: str | None = None
    top_k: int
    latency_ms: float
    embedder: str
    index_backend: str
    results: list[SearchResult]


class ProductListResponse(BaseModel):
    products: list[Product]

