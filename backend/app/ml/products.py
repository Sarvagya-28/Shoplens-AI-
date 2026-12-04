from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ProductRecord:
    id: str
    title: str
    category: str
    image_path: str
    price: float | None = None
    brand: str | None = None
    description: str | None = None
    tags: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "ProductRecord":
        return cls(
            id=str(value["id"]),
            title=str(value["title"]),
            category=str(value["category"]),
            image_path=str(value["image_path"]),
            price=float(value["price"]) if value.get("price") is not None else None,
            brand=str(value["brand"]) if value.get("brand") is not None else None,
            description=str(value["description"]) if value.get("description") is not None else None,
            tags=[str(tag) for tag in value.get("tags", [])],
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "image_path": self.image_path,
            "price": self.price,
            "brand": self.brand,
            "description": self.description,
            "tags": self.tags,
        }

    def text_for_embedding(self) -> str:
        parts = [
            self.title,
            self.category,
            self.brand or "",
            self.description or "",
            " ".join(self.tags),
        ]
        return " ".join(part for part in parts if part).strip()


def load_products(path: Path) -> list[ProductRecord]:
    with path.open("r", encoding="utf-8") as file:
        raw = json.load(file)
    if not isinstance(raw, list):
        raise ValueError(f"Expected a JSON list in {path}")
    return [ProductRecord.from_dict(item) for item in raw]


def save_products(products: list[ProductRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump([product.to_dict() for product in products], file, indent=2)
        file.write("\n")


def product_image_path(product: ProductRecord, data_dir: Path) -> Path:
    image_path = Path(product.image_path)
    if image_path.is_absolute():
        return image_path
    return data_dir / image_path

