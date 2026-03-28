FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
RUN useradd -ms /bin/bash appuser
WORKDIR /home/appuser/app
RUN chown -R appuser:appuser /home/appuser
COPY pyproject.toml ./
COPY libs/common_models libs/common_models/
COPY services/producers/gateway_producer services/producers/gateway_producer/
USER appuser
RUN uv sync --package gateway_producer --no-dev
CMD ["uv", "run", "--package", "gateway_producer", "python", "services/producers/gateway_producer/main.py"]
