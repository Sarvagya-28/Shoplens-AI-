from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw

from backend.app.config import settings
from backend.app.ml.products import ProductRecord, save_products


DEMO_PRODUCTS = [
    ("p001", "White Running Shoes", "Shoes", "Stride", "white", 89.0, ["running", "sport", "mesh"]),
    ("p002", "Black Leather Chelsea Boots", "Shoes", "Northline", "black", 128.0, ["boots", "leather", "formal"]),
    ("p003", "Coral Summer Dress", "Dresses", "Aster", "coral", 74.0, ["dress", "summer", "flowy"]),
    ("p004", "Navy Denim Jacket", "Outerwear", "Rivet", "navy", 96.0, ["jacket", "denim", "casual"]),
    ("p005", "Forest Green Canvas Backpack", "Bags", "Trail", "green", 58.0, ["bag", "backpack", "canvas"]),
    ("p006", "Tan Leather Tote Bag", "Bags", "Harbor", "tan", 112.0, ["bag", "tote", "leather"]),
    ("p007", "Red Graphic Cotton T-Shirt", "Tops", "Pixel", "red", 29.0, ["shirt", "cotton", "graphic"]),
    ("p008", "Sky Blue Oxford Shirt", "Tops", "Atlas", "blue", 52.0, ["shirt", "button", "formal"]),
    ("p009", "Charcoal Slim Fit Jeans", "Bottoms", "Rivet", "gray", 68.0, ["jeans", "denim", "slim"]),
    ("p010", "Beige Pleated Midi Skirt", "Bottoms", "Aster", "beige", 63.0, ["skirt", "pleated", "midi"]),
    ("p011", "Rose Gold Minimal Watch", "Accessories", "Minute", "pink", 149.0, ["watch", "minimal", "metal"]),
    ("p012", "Amber Square Sunglasses", "Accessories", "Sol", "amber", 44.0, ["sunglasses", "square", "summer"]),
    ("p013", "Ivory Knit Hoodie", "Outerwear", "Loop", "ivory", 82.0, ["hoodie", "knit", "casual"]),
    ("p014", "Purple Trail Running Shoes", "Shoes", "Stride", "purple", 94.0, ["running", "shoe", "trail"]),
    ("p015", "Olive Utility Cargo Pants", "Bottoms", "Field", "olive", 72.0, ["cargo", "pants", "utility"]),
    ("p016", "Yellow Floral Wrap Dress", "Dresses", "Aster", "yellow", 79.0, ["dress", "floral", "wrap"]),
]


COLOR_MAP = {
    "white": (238, 237, 228),
    "black": (28, 29, 33),
    "coral": (224, 92, 79),
    "navy": (34, 55, 91),
    "green": (42, 112, 83),
    "tan": (185, 139, 88),
    "red": (198, 55, 55),
    "blue": (83, 151, 210),
    "gray": (82, 87, 94),
    "beige": (204, 181, 134),
    "pink": (219, 149, 158),
    "amber": (209, 142, 55),
    "ivory": (230, 224, 199),
    "purple": (118, 82, 174),
    "olive": (96, 117, 73),
    "yellow": (226, 192, 65),
}


def create_demo_dataset(out_path: Path, data_dir: Path = settings.data_dir) -> list[ProductRecord]:
    image_dir = data_dir / "demo" / "images"
    image_dir.mkdir(parents=True, exist_ok=True)

    products: list[ProductRecord] = []
    for product_id, title, category, brand, color, price, tags in DEMO_PRODUCTS:
        image_file = image_dir / f"{product_id}-{slugify(title)}.png"
        draw_product_image(image_file, category, COLOR_MAP[color], title)
        products.append(
            ProductRecord(
                id=product_id,
                title=title,
                category=category,
                image_path=str(image_file.relative_to(data_dir)),
                price=price,
                brand=brand,
                description=f"{title} from {brand}, optimized for {', '.join(tags[:2])}.",
                tags=tags + [color],
            )
        )

    save_products(products, out_path)
    return products


def preprocess_fashion_dataset(raw_csv: Path, images_dir: Path, out_path: Path, data_dir: Path) -> list[ProductRecord]:
    df = pd.read_csv(raw_csv)
    required = {"image", "category", "title"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required dataset columns: {', '.join(sorted(missing))}")

    products: list[ProductRecord] = []
    for idx, row in df.iterrows():
        source_image = Path(str(row["image"]))
        if not source_image.is_absolute():
            source_image = images_dir / source_image
        if not source_image.exists():
            continue

        product_id = str(row["id"]) if "id" in df.columns and not pd.isna(row["id"]) else f"fashion-{idx:06d}"
        target_dir = data_dir / "processed" / "images"
        target_dir.mkdir(parents=True, exist_ok=True)
        target_image = target_dir / f"{product_id}{source_image.suffix.lower() or '.jpg'}"
        if not target_image.exists():
            Image.open(source_image).convert("RGB").save(target_image)

        products.append(
            ProductRecord(
                id=product_id,
                title=str(row["title"]),
                category=str(row["category"]),
                image_path=str(target_image.relative_to(data_dir)),
                brand=str(row["brand"]) if "brand" in df.columns and not pd.isna(row["brand"]) else None,
                description=str(row["description"])
                if "description" in df.columns and not pd.isna(row["description"])
                else None,
                tags=[str(row["category"])],
            )
        )

    save_products(products, out_path)
    return products


def draw_product_image(path: Path, category: str, color: tuple[int, int, int], title: str) -> None:
    width, height = 640, 640
    image = Image.new("RGB", (width, height), (246, 246, 241))
    draw = ImageDraw.Draw(image)
    shadow = (184, 185, 180)
    accent = tuple(max(0, min(255, channel - 42)) for channel in color)

    draw.rounded_rectangle((42, 42, width - 42, height - 42), radius=28, fill=(252, 251, 247), outline=(222, 221, 216), width=3)
    draw.ellipse((128, 504, 512, 548), fill=(220, 221, 216))

    label = category.lower()
    if "shoe" in label:
        draw.rounded_rectangle((150, 352, 456, 428), radius=34, fill=color, outline=accent, width=8)
        draw.polygon([(226, 306), (366, 340), (446, 352), (250, 366)], fill=color, outline=accent)
        draw.rounded_rectangle((124, 418, 500, 452), radius=16, fill=(236, 236, 229), outline=(186, 186, 178), width=5)
        for x in range(250, 384, 28):
            draw.line((x, 360, x - 36, 405), fill=(250, 250, 246), width=5)
    elif "dress" in label:
        draw.polygon([(320, 122), (430, 492), (210, 492)], fill=color, outline=accent)
        draw.polygon([(268, 172), (194, 280), (244, 304), (304, 190)], fill=color, outline=accent)
        draw.polygon([(372, 172), (446, 280), (396, 304), (336, 190)], fill=color, outline=accent)
        draw.ellipse((282, 86, 358, 162), fill=(245, 229, 205), outline=(210, 191, 165), width=4)
    elif "bag" in label:
        draw.rounded_rectangle((190, 236, 450, 486), radius=30, fill=color, outline=accent, width=8)
        draw.arc((244, 126, 396, 296), start=190, end=350, fill=accent, width=12)
        draw.rectangle((230, 262, 410, 284), fill=accent)
        draw.rounded_rectangle((280, 340, 360, 392), radius=12, fill=(245, 242, 232), outline=accent, width=4)
    elif "outerwear" in label:
        draw.polygon([(230, 150), (410, 150), (478, 500), (374, 500), (320, 320), (266, 500), (162, 500)], fill=color, outline=accent)
        draw.line((320, 156, 320, 500), fill=(245, 245, 239), width=8)
        draw.line((262, 180, 320, 266), fill=accent, width=6)
        draw.line((378, 180, 320, 266), fill=accent, width=6)
    elif "top" in label:
        draw.polygon([(244, 154), (396, 154), (510, 268), (442, 338), (398, 292), (398, 500), (242, 500), (242, 292), (198, 338), (130, 268)], fill=color, outline=accent)
        draw.arc((276, 120, 364, 210), start=0, end=180, fill=(245, 245, 239), width=8)
    elif "bottom" in label:
        if "skirt" in title.lower():
            draw.polygon([(244, 180), (396, 180), (478, 504), (162, 504)], fill=color, outline=accent)
            for x in range(218, 423, 42):
                draw.line((320, 188, x, 496), fill=accent, width=4)
        else:
            draw.rectangle((238, 158, 402, 250), fill=color, outline=accent, width=8)
            draw.polygon([(238, 250), (316, 250), (292, 510), (206, 510)], fill=color, outline=accent)
            draw.polygon([(324, 250), (402, 250), (434, 510), (348, 510)], fill=color, outline=accent)
            draw.line((320, 168, 320, 508), fill=accent, width=6)
    else:
        if "watch" in title.lower():
            draw.rounded_rectangle((290, 112, 350, 528), radius=20, fill=accent)
            draw.ellipse((210, 210, 430, 430), fill=color, outline=accent, width=10)
            draw.ellipse((254, 254, 386, 386), fill=(248, 247, 240), outline=accent, width=5)
            draw.line((320, 320, 320, 272), fill=accent, width=6)
            draw.line((320, 320, 362, 340), fill=accent, width=6)
        else:
            draw.rounded_rectangle((160, 246, 480, 372), radius=46, fill=color, outline=accent, width=8)
            draw.rounded_rectangle((198, 274, 302, 348), radius=28, fill=(55, 55, 60))
            draw.rounded_rectangle((338, 274, 442, 348), radius=28, fill=(55, 55, 60))
            draw.arc((292, 284, 348, 346), start=200, end=340, fill=accent, width=8)

    draw.text((72, 570), title[:46], fill=(54, 55, 59))
    image.save(path)


def slugify(text: str) -> str:
    return "-".join(part for part in text.lower().replace("&", "and").split() if part)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare ShopLens AI product metadata.")
    parser.add_argument("--demo", action="store_true", help="Create a bundled demo dataset.")
    parser.add_argument("--raw-csv", type=Path, help="CSV with image, category, title columns.")
    parser.add_argument("--images-dir", type=Path, help="Directory containing dataset images.")
    parser.add_argument("--out", type=Path, default=settings.products_path, help="Output products JSON path.")
    parser.add_argument("--data-dir", type=Path, default=settings.data_dir, help="Root data directory.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.demo:
        products = create_demo_dataset(args.out, args.data_dir)
    else:
        if not args.raw_csv or not args.images_dir:
            raise SystemExit("--raw-csv and --images-dir are required unless --demo is used")
        products = preprocess_fashion_dataset(args.raw_csv, args.images_dir, args.out, args.data_dir)
    print(f"Prepared {len(products)} products at {args.out}")


if __name__ == "__main__":
    main()

