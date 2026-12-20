FROM python:3.15-slim AS base

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

ENV UV_SYSTEM_PYTHON=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

RUN apt-get update && apt-get install -y --no-install-recommends \
    libatomic1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

FROM base AS dependencies

COPY pyproject.toml uv.lock ./
RUN uv pip install --no-cache -e ".[dev]"
# Pyright downloads Node.js on first use: do it once, at build time
RUN pyright --version

FROM dependencies AS final

COPY src src
COPY tests tests
COPY quality-tools quality-tools
COPY Makefile .

ENV PYTHONPATH=/app/src

CMD ["bash"]