.PHONY: dev down test lint migrate release-apk

dev:
	docker compose up --build

down:
	docker compose down

test:
	cd server && pytest

lint:
	cd server && ruff check . && black --check .

migrate:
	cd server && alembic upgrade head

release-apk:
	./scripts/sign-and-publish-apk.sh
