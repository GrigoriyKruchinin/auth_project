dockerdev:
	docker-compose -f docker-compose.dev.yml up -d --build --remove-orphans


ruff:
	uvx ruff check . --fix
	uvx ruff format .
