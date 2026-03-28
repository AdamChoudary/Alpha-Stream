# Analyzer Consumer

A dedicated **Native Kafka Consumer** microservice.

## Responsibility
Subscribes to the `kline_1m` Kafka topic. Decodes assembled Protobuf `Candle` binaries and feeds them into the ICT technical analysis engine (Fair Value Gaps, Market Structure Shifts, Liquidity Sweeps).

## Kafka Flow
```
Kafka: kline_1m → analyzer_consumer → ICT Algorithm Engine
```

## Kafka Consumer Group
`analyzer-group` — Multiple K8s replicas partition the symbol workload across the group.

## Local Development

```bash
uv sync
cp .env.example .env
uv run python analyzer_consumer/main.py
```

## Tests
```bash
uv run pytest
```
