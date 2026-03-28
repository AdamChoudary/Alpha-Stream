# Gateway Consumer

A dedicated **Native Kafka Consumer** microservice.

## Responsibility
Subscribes to the `trade_signals` Kafka topic. Decodes high-value Protobuf `TradeSignal` binaries, converts them to JSON, and broadcasts them in real-time to all connected frontend WebSocket clients.

## Kafka Flow
```
Kafka: trade_signals → gateway_consumer → WebSocket → Browser
```

## Kafka Consumer Group
`gateway-group` — Singleton consumer; Frontend connections are maintained in-memory.

## Exposed Port
`8000` — FastAPI WebSocket endpoint: `ws://<host>/ws/signals`

## Local Development

```bash
uv sync
cp .env.example .env
uv run uvicorn gateway_consumer.main:app --host 0.0.0.0 --port 8000 --reload
```

## Tests
```bash
uv run pytest
```
