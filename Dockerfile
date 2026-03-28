# Use a lightweight Python base image
FROM python:3.13-slim

# Install UV from the official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set the working directory
WORKDIR /app

# Copy the entire workspace (services and shared libs)
COPY . /app

# The service we want to start (e.g., "ingestion", "aggregator", "ict_analyzer", "api_gateway")
ARG SERVICE_NAME
ENV SERVICE_NAME=${SERVICE_NAME}

# Tell UV to only sync the dependencies required for the specific service
RUN uv sync --package ${SERVICE_NAME} --no-dev

# Expose standard container port
EXPOSE 8000

# Start the specific microservice via UV
CMD ["sh", "-c", "cd services/${SERVICE_NAME} && uv run uvicorn main:app --host 0.0.0.0 --port 8000"]
