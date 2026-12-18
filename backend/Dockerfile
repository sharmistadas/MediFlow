# Build from the project root:
# docker compose build
FROM python:3.13-slim

WORKDIR /app
RUN pip install --no-cache-dir uv
COPY backend/pyproject.toml ./
RUN uv sync --no-dev
COPY backend/app ./app
COPY backend/scripts ./scripts
COPY database ../database
COPY documents ../documents

ENV DB_PATH=data/mediflow.db
ENV DOCS_DIR=../documents
ENV SQL_DIR=../database
ENV CORS_ORIGINS=http://localhost:3000
EXPOSE 8000
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
