from __future__ import annotations

import argparse
from pathlib import Path

from backend.app.config import settings
from backend.app.ml.embeddings import create_embedder
from backend.app.ml.index import ProductIndex
from backend.app.ml.preprocess import create_demo_dataset
from backend.app.ml.products import load_products


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build ShopLens AI vector indexes.")
    parser.add_argument("--products", type=Path, default=settings.products_path)
    parser.add_argument("--index-dir", type=Path, default=settings.index_dir)
    parser.add_argument("--data-dir", type=Path, default=settings.data_dir)
    parser.add_argument("--embedder", default=settings.embedder_backend)
    parser.add_argument("--demo", action="store_true", help="Create demo products before indexing.")
    parser.add_argument("--hybrid-image-weight", type=float, default=0.5)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.demo or not args.products.exists():
        create_demo_dataset(args.products, args.data_dir)

    embedder = create_embedder(args.embedder)
    products = load_products(args.products)
    index = ProductIndex.build(
        products,
        embedder,
        args.data_dir,
        args.index_dir,
        hybrid_image_weight=args.hybrid_image_weight,
    )
    print(
        f"Built {len(products)} product vectors with {index.embedder_name} "
        f"using {index.index_backend} at {args.index_dir}"
    )


if __name__ == "__main__":
    main()

