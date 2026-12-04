.PHONY: demo-index evaluate api frontend install-backend install-frontend

install-backend:
	python3 -m venv .venv
	.venv/bin/pip install -r backend/requirements.txt

install-frontend:
	cd frontend && npm install

demo-index:
	python3 -m backend.app.ml.preprocess --demo
	python3 -m backend.app.ml.build_index --demo --embedder $${SHOPLENS_EMBEDDER:-fallback}

evaluate:
	python3 -m backend.app.ml.evaluate --embedder $${SHOPLENS_EMBEDDER:-fallback} --k 5

api:
	uvicorn backend.app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

