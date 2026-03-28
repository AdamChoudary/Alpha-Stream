# Ingestion Producer

A dedicated **Native Kafka Producer** microservice.

## Responsibility
Listens to live Binance WebSocket price feeds and serializes raw tick data into [Protobuf](../../protobufs/models.proto) binary format, then pushes it directly to the Apache Kafka `raw_ticks` topic.

## Kafka Flow
```
Binance WebSocket → ingestion_producer → Kafka: raw_ticks
```

## Local Development

```bash
# Install dependencies
uv sync

# Copy and fill in environment variables
cp .env.example .env

# Run the producer (requires Kafka running)
uv run python ingestion_producer/main.py
```

## Tests
```bash
uv run pytest
```
