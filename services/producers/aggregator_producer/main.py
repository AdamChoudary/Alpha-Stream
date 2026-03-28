import asyncio
from aiokafka import AIOKafkaProducer

from common_models import Candle
from common_models.logger import get_logger
from common_models.config import settings

logger = get_logger("aggregator-producer")

async def run_producer():
    """
    Dedicated Messaging Producer for the Aggregator Service.
    Receives assembled OHLC tuples from the core engine and efficiently 
    broadcasts the packed Protobuf into the 'kline_1m' topic.
    """
    producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_broker,
        value_serializer=lambda v: v.SerializeToString() # Native Protobuf encoding
    )
    
    await producer.start()
    logger.info(f"Native Kafka Producer active. Routing 'kline_1m' to {settings.kafka_broker}")
    
    try:
        # In a real microservice, this block would accept internal REST/gRPC payloads 
        # from the core aggregator logic layer.
        logger.info("Awaiting core aggregator dispatches...")
        while True:
            # Example representation of an event loop standing by.
            await asyncio.sleep(60) 
            
    except Exception as e:
        logger.error(f"Producer failed: {e}")
    finally:
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(run_producer())
