

test:
	@uv run pytest tests/ -v



#
# Pre-commit commands
#
precommit:
	@uv run pre-commit run --all-files

precommit-update:
	@uv run pre-commit autoupdate
