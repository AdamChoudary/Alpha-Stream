# AlphaStream: Apache Kafka Architecture Guide

Welcome to the backend documentation for AlphaStream. This document explicitly outlines how Apache Kafka is utilized to guarantee zero-data-loss, extremely high-throughput, and decoupled microservice communication.

## 1. The Separation of Concerns
AlphaStream organizes microservices strictly based on their interaction with the Kafka Event Bus:

*   **`services/producers/`**: Applications that ONLY write to Kafka. (e.g., `ingestion` pulling from Binance).
*   **`services/consumers/`**: Applications that read from Kafka. (e.g., `aggregator`, `ict_analyzer`, `api_gateway`). Note that stream processors (like the `aggregator`) act as both consumers and producers simultaneously.

## 2. Core Kafka Concepts Used Here

### A. Topics (The Channels)
Kafka organizes streams of records into **Topics**. AlphaStream defines three sequential topics:
1.  `raw_ticks`: Highly volatile, rapid-fire price data.
2.  `kline_1m`: Time-aggregated, structured OHLC candles.
3.  `trade_signals`: Extremely rare, highly valuable AI trading thesis alerts.

### B. Consumer Groups (The Scalability Engine)
When Dapr subscribes to Kafka on behalf of our Python microservices, it uses the Kubernetes `app-id` as the **Kafka Consumer Group ID**.

*Example Scenario:*
If Binance starts sending 100,000 limits a second, one `ict_analyzer` pod might choke. Because we defined `# replicas: 3` in `k8s/applications/ict-analyzer.yaml`, K8s spins up 3 pods. 
Because all 3 share the `ict-analyzer` Consumer Group, Kafka dynamically **load-balances** the load across the 3 pods. No two pods evaluate the exact same candle. This guarantees exactly-once processing at scale.

### C. Partitions (Parallelism)
Topics are split into Partitions. AlphaStream relies on Dapr's default Kafka component behavior, which utilizes the `symbol` (e.g., `BTCUSDT`) as the message **Partition Key**. 
This guarantees that all BTC trades go to Partition 1, and all ETH trades go to Partition 2. This strict ordering prevents Race Conditions where an older candle might be processed after a newer candle.

### D. Offset Commits (Guaranteed Delivery)
When our FastAPI workers process a message, they return:
```python
return {"status": "SUCCESS"}
```
Dapr reads this HTTP 200 OK and then explicitly tells the Kafka Broker to **Commit the Offset**. 
If OpenAI crashes or our algorithm hits a `ZeroDivisionError`, FastAPI returns a 500 error. Dapr sees the failure, **DOES NOT** commit the offset, and Kafka will safely re-deliver the message to another pod. Zero data loss.
