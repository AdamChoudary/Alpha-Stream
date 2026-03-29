# AlphaStream: Distributed ICT Trading Engine

AlphaStream is a professional-grade, event-driven trading signal engine built to identify institutional trading patterns (Inner Circle Trader - ICT) in real-time.

## 🎯 Project Vision
To bridge the gap between retail trading techniques and high-frequency distributed systems. AlphaStream uses a native Micro-Kafka architecture to process thousands of price updates per second and deliver precise algorithmic trade signals via WebSockets.

## 📖 Core Documentation
- **[Requirements & ICT Logic](REQUIREMENTS.md)**: Detailed definitions of FVG, MSS, and Liquidity patterns.
- **[Architecture Overview](architecture_diagram.md)**: Data flow and Kafka topic mapping.
- **[Deployment Guide](walkthrough.md)**: How to run the stack on Docker and Kubernetes.

## 🛠️ Technology Stack
- **Broker**: Apache Kafka (Native binary serialization)
- **Serialization**: Protocol Buffers (Protobuf)
- **Microservices**: Python 3.13 (Native workers + FastAPI Gateway)
- **Database**: MongoDB (Async persistence)
- **Infrastructure**: Kubernetes (Self-healing deployments)
- **Package Management**: UV (Monorepo workspaces)

## 📡 Data Flow
`Binance WS` → `Ingestion` → `Aggregator` → `ICT Analyzer` → `API Gateway` → `Next.js/Dashboard`

---
*Built with expertise in distributed systems and algorithmic trading.*
