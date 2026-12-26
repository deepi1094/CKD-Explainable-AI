.PHONY: setup data train web serve test e2e lint

setup:
	python -m venv .venv
	.venv/bin/pip install -e ".[dev]"
	cd web && npm ci

data:
	.venv/bin/ckd-xai download

train:
	.venv/bin/ckd-xai train

web:
	cd web && npm run build

serve:
	.venv/bin/ckd-xai serve

test:
	.venv/bin/pytest
	cd web && npm test

e2e: web
	cd web && npm run e2e

lint:
	.venv/bin/ruff check src tests dashboard
	.venv/bin/ruff format --check src tests dashboard
	.venv/bin/mypy
	cd web && npm run typecheck && npm run lint
