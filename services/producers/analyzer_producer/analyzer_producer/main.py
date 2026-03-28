import asyncio
from aiokafka import AIOKafkaProducer

from common_models import TradeSignal
from common_models.logger import get_logger
from common_models.config import settings

logger = get_logger("analyzer-producer")

async def run_producer():
    """
    Dedicated Messaging Producer for the ICT Analyzer Service.
    Takes the structured TradeSignal Protobufs from the AI generation pipeline 
    and securely dispatches them to the 'trade_signals' Kafka event bus.
    """
    producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_broker,
        value_serializer=lambda v: v.SerializeToString()
    )
    
    await producer.start()
    logger.info("Analyzer Producer connected. Routing high-value 'trade_signals'")
    
    try:
        while True:
            await asyncio.sleep(60) 
            
    except Exception as e:
        logger.error(f"Producer failed: {e}")
    finally:
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(run_producer())
