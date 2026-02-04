.PHONY: backend-install backend-run backend-test backend-lint frontend-install frontend-run seed docker-up docker-down docker-enterprise

backend-install:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r backend/requirements.txt

backend-run:
	. .venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --app-dir backend

backend-test:
	. .venv/bin/activate && pytest backend/tests

backend-lint:
	. .venv/bin/activate && ruff backend/app backend/tests

frontend-install:
	cd frontend && npm install

frontend-run:
	cd frontend && npm run dev

seed:
	. .venv/bin/activate && python scripts/seed_demo.py --tenant orion-bank --count 400 --fraud 0.3 --seed 7

docker-up:
	docker compose up --build

docker-down:
	docker compose down

docker-enterprise:
	docker compose -f docker-compose.enterprise.yml up --build
