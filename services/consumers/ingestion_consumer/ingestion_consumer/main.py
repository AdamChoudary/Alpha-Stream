import asyncio
import json
from aiokafka import AIOKafkaConsumer

from common_models.logger import get_logger
from common_models.config import settings

logger = get_logger("ingestion-consumer")

async def run_consumer():
    """
    Dedicated Messaging Consumer for the Ingestion Service.
    Because the Ingestion engine is primarily a Producer, this Consumer proxy 
    allows the Ingestion engine to natively subscribe to Admin commands 
    (e.g., 'PAUSE_BINANCE', 'RESUME', or 'CHANGE_SYMBOL').
    """
    consumer = AIOKafkaConsumer(
        "admin_commands",
        bootstrap_servers=settings.kafka_broker,
        group_id="ingestion-admin",
        value_deserializer=lambda m: json.loads(m.decode("utf-8"))
    )
    
    await consumer.start()
    logger.info("Ingestion Consumer active. Awaiting override commands...")
    
    try:
        async for msg in consumer:
            command = msg.value
            logger.warning(f"-> Administrator Override Code Received: {command.get('action')}")
            
    except Exception as e:
        logger.error(f"Kafka Consumer Loop crashed: {e}")
    finally:
        await consumer.stop()

if __name__ == "__main__":
    asyncio.run(run_consumer())
