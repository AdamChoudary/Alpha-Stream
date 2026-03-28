FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
RUN useradd -ms /bin/bash appuser
WORKDIR /home/appuser/app
RUN chown -R appuser:appuser /home/appuser
COPY pyproject.toml ./
COPY libs/common_models libs/common_models/
COPY services/producers/analyzer_producer services/producers/analyzer_producer/
USER appuser
RUN uv sync --package analyzer_producer --no-dev
CMD ["uv", "run", "--package", "analyzer_producer", "python", "services/producers/analyzer_producer/main.py"]
