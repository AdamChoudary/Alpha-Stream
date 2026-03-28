FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
RUN useradd -ms /bin/bash appuser
WORKDIR /home/appuser/app
RUN chown -R appuser:appuser /home/appuser
COPY pyproject.toml ./
COPY libs/common_models libs/common_models/
COPY services/consumers/ingestion_consumer services/consumers/ingestion_consumer/
USER appuser
RUN uv sync --package ingestion_consumer --no-dev
CMD ["uv", "run", "--package", "ingestion_consumer", "python", "services/consumers/ingestion_consumer/main.py"]
