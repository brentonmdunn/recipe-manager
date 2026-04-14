# Stage 1: Build frontend
FROM node:22-alpine AS frontend-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Python backend
FROM python:3.11-slim AS backend

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app/backend

# Install dependencies (cached layer)
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Copy source
COPY backend/ ./

# Copy built frontend into static/
COPY --from=frontend-build /app/frontend/dist ./static/

# Data directory (will be overridden by volume)
RUN mkdir -p /data/images

ENV DATABASE_URL=sqlite+aiosqlite:////data/recipes.db
ENV IMAGES_DIR=/data/images
ENV STATIC_DIR=/app/backend/static

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
