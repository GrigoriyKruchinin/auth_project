FROM ghcr.io/astral-sh/uv:python3.12-alpine

WORKDIR /auth-project

COPY pyproject.toml uv.lock README.md ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project --no-editable

COPY . /auth-project

RUN uv sync --locked --no-editable

COPY entrypoint.sh ./

RUN chmod +x entrypoint.sh

ENV PATH="/auth-project/.venv/bin:$PATH"

ENTRYPOINT ["sh", "entrypoint.sh"]