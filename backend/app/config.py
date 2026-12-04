from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]


def _csv_env(name: str, default: str) -> list[str]:
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str = "ShopLens AI"
    data_dir: Path = Path(os.getenv("SHOPLENS_DATA_DIR", ROOT_DIR / "data"))
    products_path: Path = Path(
        os.getenv("SHOPLENS_PRODUCTS_PATH", ROOT_DIR / "data" / "demo" / "products.json")
    )
    index_dir: Path = Path(os.getenv("SHOPLENS_INDEX_DIR", ROOT_DIR / "data" / "index"))
    embedder_backend: str = os.getenv("SHOPLENS_EMBEDDER", "fallback")
    cors_origins: list[str] = None  # type: ignore[assignment]
    default_top_k: int = int(os.getenv("SHOPLENS_TOP_K", "8"))

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "cors_origins",
            _csv_env(
                "SHOPLENS_CORS_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
            ),
        )


settings = Settings()

