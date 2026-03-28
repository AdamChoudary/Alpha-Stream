FROM python:3.13-slim

# Install UV
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Security: Non-root user
RUN useradd -ms /bin/bash appuser
WORKDIR /home/appuser/app
RUN chown -R appuser:appuser /home/appuser

# Copy only this service's isolated dependency graph
COPY pyproject.toml ./
COPY ingestion_producer/ ingestion_producer/

# Copy shared Protobuf library
COPY ../../libs/common_models ./libs/common_models/

USER appuser
RUN uv sync --no-dev

# Headless worker - no exposed port required
CMD ["uv", "run", "python", "ingestion_producer/main.py"]
