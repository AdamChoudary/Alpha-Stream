import asyncio
import json
import websockets
from aiokafka import AIOKafkaProducer
from datetime import datetime

from common_models import TradeTick
from common_models.logger import get_logger
from common_models.config import settings

logger = get_logger("ingestion-producer")

async def run_producer():
    """
    Dedicated Messaging Producer for Ingestion.
    Connects to External source, builds Protobuf, and aggressively streams to Native Kafka.
    """
    producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_broker,
        # Native Protobuf Serialization!
        value_serializer=lambda v: v.SerializeToString()
    )
    
    await producer.start()
    logger.info(f"Native Kafka Producer connected to {settings.kafka_broker}")
    
    try:
        async with websockets.connect(settings.binance_ws_url) as ws:
            logger.info("Streaming trade ticks...")
            while True:
                data = json.loads(await ws.recv())
                
                # Instantiate Native Protobuf Object
                tick = TradeTick(
                    symbol="BTCUSDT",
                    price=float(data['p']),
                    quantity=float(data['q']),
                    timestamp=datetime.utcnow().isoformat()
                )
                
                # Native push to Kafka 'raw_ticks' topic
                await producer.send_and_wait("raw_ticks", tick)
                logger.debug(f"-> Produced Protobuf: {tick.symbol} @ {tick.price}")
    except Exception as e:
        logger.error(f"Producer failed: {e}")
    finally:
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(run_producer())
