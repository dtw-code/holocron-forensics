# P1 tooling. On Windows use the venv interpreter directly, or run the commands
# in the README; these targets assume `python` is the project environment.
PY ?= python

.PHONY: api web seed check test fixtures help

help:
	@echo "make api      - backend on :8000 (API explorer at /docs)"
	@echo "make web      - frontend on :5173"
	@echo "make seed     - pre-warm the demo handles, then smoke-test them"
	@echo "make check    - report which demo handles are cached, fetch nothing"
	@echo "make test     - backend test suite"
	@echo "make fixtures - regenerate fixtures/ (P1 only, on main only)"

api:
	cd backend && $(PY) -m uvicorn app.main:app --reload --port 8000

web:
	cd frontend && npm run dev

# Run this before judging. A cold ingest of a heavy handle takes seconds and
# Codeforces rate-limits to one request per two seconds; the demo should never
# be the first fetch of a handle.
seed:
	$(PY) scripts/seed.py

check:
	$(PY) scripts/seed.py --check

test:
	cd backend && $(PY) -m pytest -q

fixtures:
	$(PY) scripts/gen_fixtures.py
