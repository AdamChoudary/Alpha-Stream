# Aggregator Consumer

A dedicated **Native Kafka Consumer** microservice.

## Responsibility
Subscribes to the `raw_ticks` Kafka topic, decodes raw Protobuf `TradeTick` binaries, and feeds them into the OHLC candle aggregation logic. When a 1-minute candle is complete, it calls the `aggregator_producer` to publish it downstream.

## Kafka Flow
```
Kafka: raw_ticks → aggregator_consumer → OHLC Engine
```

## Kafka Consumer Group
`aggregator-group` — Enables horizontal scaling: multiple replicas automatically load-balance partitions.

## Local Development

```bash
uv sync
cp .env.example .env
uv run python aggregator_consumer/main.py
```

## Tests
```bash
uv run pytest
```
