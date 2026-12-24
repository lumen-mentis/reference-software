# Backend API image (FastAPI + core library). Build context: repository root.
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN useradd --system --uid 10001 --home-dir /app app \
 && mkdir -p /data && chown app:app /data

WORKDIR /app
COPY core/ /app/core/
COPY backend/requirements.lock /app/backend/requirements.lock
RUN pip install -r /app/backend/requirements.lock
COPY backend/pyproject.toml /app/backend/pyproject.toml
COPY backend/app/ /app/backend/app/
COPY backend/config/ /app/backend/config/
RUN pip install --no-deps /app/core /app/backend

USER app
WORKDIR /app/backend
ENV CHATBOT_CONFIG_DIR=/app/backend/config \
    DATABASE_URL=sqlite:////data/lumen.db
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=2).status == 200 else 1)"
CMD ["uvicorn", "app.main:create_app_from_env", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
