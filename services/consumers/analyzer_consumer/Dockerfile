FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
RUN useradd -ms /bin/bash appuser
WORKDIR /home/appuser/app
RUN chown -R appuser:appuser /home/appuser

COPY pyproject.toml ./
COPY analyzer_consumer/ analyzer_consumer/
COPY ../../libs/common_models ./libs/common_models/

USER appuser
RUN uv sync --no-dev

EXPOSE 8002
CMD ["uv", "run", "uvicorn", "analyzer_consumer.main:app", "--host", "0.0.0.0", "--port", "8002"]
