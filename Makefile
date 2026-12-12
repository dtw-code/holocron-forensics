.PHONY: api web seed test

api:
	cd backend && python -m uvicorn app.main:app --reload --port 8000

web:
	cd frontend && npm run dev

seed:
	python scripts/seed.py

test:
	cd backend && python -m pytest -q
