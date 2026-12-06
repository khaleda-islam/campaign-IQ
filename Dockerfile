FROM node:24.13.0-bookworm-slim AS frontend-build

WORKDIR /build

COPY package.json package-lock.json ./
RUN npm ci

COPY tsconfig.json vite.config.ts ./
COPY src/frontend ./src/frontend
RUN npm run build


FROM python:3.14.3-slim-bookworm AS python-dependencies

ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

RUN python -m pip install --no-cache-dir uv==0.9.14
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project


FROM python:3.14.3-slim-bookworm AS runtime

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONPATH="/app/src" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --system --uid 10001 --user-group --no-create-home \
    --shell /usr/sbin/nologin campaigniq

COPY --from=python-dependencies /opt/venv /opt/venv
COPY --chown=10001:10001 src/backend/app /app/src/backend/app
COPY --chown=10001:10001 src/model/__init__.py src/model/data_preparation.py /app/src/model/
COPY --chown=10001:10001 src/model/campaigniq_pipeline.joblib \
    src/model/campaigniq_pipeline.metadata.json /app/src/model/
COPY --from=frontend-build --chown=10001:10001 /build/dist /app/dist

USER 10001:10001

EXPOSE 7860

CMD ["sh", "-c", "exec uvicorn app.main:app --app-dir /app/src/backend --host 0.0.0.0 --port \"${PORT:-7860}\""]
