# ShopLens AI

ShopLens AI is a multimodal product search engine for e-commerce retrieval. It supports:

- Text search: `"white running shoes"`
- Image search: uploaded product image
- Hybrid search: image plus natural-language intent

The project demonstrates a modern retrieval pipeline: CLIP-style embeddings, vector indexing, cosine similarity with inner product search, FastAPI endpoints, a React + Tailwind interface, and offline evaluation metrics.

## Architecture

```mermaid
flowchart LR
    A["Fashion product data"] --> B["Preprocessing"]
    B --> C["Image + text metadata"]
    C --> D["CLIP / OpenCLIP / HF CLIP embeddings"]
    D --> E["Normalized vectors"]
    E --> F["FAISS IndexFlatIP"]
    F --> G["FastAPI search endpoints"]
    G --> H["React + Tailwind UI"]
    C --> I["Evaluation: P@K, R@K, mAP"]
```

## Repository Layout

```text
backend/
  app/
    api/              FastAPI routes
    ml/               preprocessing, embeddings, indexing, evaluation
    models/           Pydantic response schemas
    services/         search orchestration
frontend/
  src/                React + Tailwind application
data/
  demo/               generated demo products and images
  index/              generated vector artifacts
scripts/
  build_demo_index.sh convenience pipeline
tests/
```

## Backend

Install runtime dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

For FAISS indexing:

```bash
pip install -r backend/requirements-faiss.txt
```

For real CLIP models:

```bash
pip install -r backend/requirements-clip.txt
```

Generate demo products, build vectors, and run evaluation:

```bash
SHOPLENS_EMBEDDER=fallback bash scripts/build_demo_index.sh
```

Run the API:

```bash
uvicorn backend.app.main:app --reload --port 8000
```

OpenAPI docs are available at [http://localhost:8000/docs](http://localhost:8000/docs).

## Embedding Backends

Set `SHOPLENS_EMBEDDER` to one of:

- `fallback`: deterministic offline demo embedder
- `openclip`: OpenCLIP ViT-B/32
- `hf_clip`: HuggingFace `openai/clip-vit-base-patch32`
- `auto`: try OpenCLIP, then HuggingFace CLIP, then fallback

The fallback embedder keeps the app runnable without model downloads. For portfolio demos with real multimodal semantics, use `openclip` or `hf_clip`.

## Dataset Pipeline

The preprocessing pipeline expects a Fashion Product Images-style CSV with:

```text
image,category,title
```

Optional columns are supported:

```text
id,brand,description
```

Preprocess a dataset:

```bash
python3 -m backend.app.ml.preprocess \
  --raw-csv data/raw/products.csv \
  --images-dir data/raw/images \
  --out data/processed/products.json
```

Build an index from processed products:

```bash
python3 -m backend.app.ml.build_index \
  --products data/processed/products.json \
  --index-dir data/index \
  --embedder openclip
```

## API

```http
POST /search/text
POST /search/image
POST /search/hybrid
GET  /product/{id}
GET  /products
GET  /health
```

Text search example:

```bash
curl -X POST http://localhost:8000/search/text \
  -H "Content-Type: application/json" \
  -d '{"query":"white running shoes","top_k":5}'
```

Image search example:

```bash
curl -X POST http://localhost:8000/search/image \
  -F "image=@data/demo/images/p001-white-running-shoes.png" \
  -F "top_k=5"
```

Hybrid search example:

```bash
curl -X POST http://localhost:8000/search/hybrid \
  -F "text=trail running shoes" \
  -F "image=@data/demo/images/p014-purple-trail-running-shoes.png" \
  -F "top_k=5" \
  -F "image_weight=0.55"
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```

The app runs at [http://localhost:5173](http://localhost:5173). Set `VITE_API_URL` if the backend is not on `http://localhost:8000`.

## Evaluation

Evaluation uses category labels as relevance judgments:

```bash
python3 -m backend.app.ml.evaluate --k 5 --embedder fallback
```

Metrics:

- Precision@K
- Recall@K
- mAP@K

## Notes

The vector layer creates normalized text, image, and hybrid vectors. When `faiss-cpu` is installed, the project uses `faiss.IndexFlatIP`, which is equivalent to cosine similarity for normalized vectors. Without FAISS, the exact same scoring path runs with NumPy so local development and tests still work.

