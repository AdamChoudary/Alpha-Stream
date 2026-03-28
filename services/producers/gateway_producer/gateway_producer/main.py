import asyncio
import json
from aiokafka import AIOKafkaProducer

from common_models.logger import get_logger
from common_models.config import settings

logger = get_logger("gateway-producer")

async def run_producer():
    """
    Dedicated Messaging Producer for the API Gateway.
    Pushes client-side telemetry (e.g., connection drops, WebSocket active counts)
    back to a distinct Kafka topic. Establishing fully mirrored Native Kafka capabilities.
    """
    producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_broker,
        value_serializer=lambda v: json.dumps(v).encode("utf-8")
    )
    
    await producer.start()
    logger.info("Gateway Producer connected. Routing telemetry to 'client_metrics' topic.")
    
    try:
        while True:
            # Emulate collecting 1 minute of telemetry 
            await asyncio.sleep(60)
            
            payload = {"active_clients": 42, "dropped_connections": 0}
            await producer.send_and_wait("client_metrics", payload)
            
    except Exception as e:
        logger.error(f"Producer failed: {e}")
    finally:
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(run_producer())
