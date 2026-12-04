from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from backend.app.config import settings
from backend.app.models.schemas import Product, ProductListResponse, SearchResponse, TextSearchRequest
from backend.app.services.search_service import SearchService, get_search_service


router = APIRouter()


@router.get("/health")
def health(service: SearchService = Depends(get_search_service)) -> dict[str, str | int]:
    return {
        "status": "ok",
        "products": len(service.index.products),
        "embedder": service.embedder.name,
        "index_backend": service.index.index_backend,
    }


@router.get("/products", response_model=ProductListResponse)
def list_products(service: SearchService = Depends(get_search_service)) -> ProductListResponse:
    return ProductListResponse(products=service.list_products())


@router.post("/search/text", response_model=SearchResponse)
def search_text(
    payload: TextSearchRequest,
    service: SearchService = Depends(get_search_service),
) -> SearchResponse:
    return service.search_text(payload.query, payload.top_k)


@router.post("/search/image", response_model=SearchResponse)
async def search_image(
    image: UploadFile = File(...),
    top_k: int = Form(settings.default_top_k),
    service: SearchService = Depends(get_search_service),
) -> SearchResponse:
    return service.search_image(await image.read(), top_k)


@router.post("/search/hybrid", response_model=SearchResponse)
async def search_hybrid(
    text: str = Form(...),
    image: UploadFile = File(...),
    top_k: int = Form(settings.default_top_k),
    image_weight: float = Form(0.55),
    service: SearchService = Depends(get_search_service),
) -> SearchResponse:
    image_weight = min(max(image_weight, 0.0), 1.0)
    return service.search_hybrid(text, await image.read(), top_k, image_weight)


@router.get("/product/{product_id}", response_model=Product)
def get_product(product_id: str, service: SearchService = Depends(get_search_service)) -> Product:
    product = service.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

