#!/usr/bin/env bash
set -euo pipefail

python3 -m backend.app.ml.preprocess --demo
python3 -m backend.app.ml.build_index --demo --embedder "${SHOPLENS_EMBEDDER:-fallback}"
python3 -m backend.app.ml.evaluate --embedder "${SHOPLENS_EMBEDDER:-fallback}" --k 5

