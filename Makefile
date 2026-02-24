start:
	@docker compose up -d --build

stop:
	@docker compose down

test:
	@uv run pytest tests/ -v

precommit:
	@uv run pre-commit run --all-files

precommit-update:
	@uv run pre-commit autoupdate
