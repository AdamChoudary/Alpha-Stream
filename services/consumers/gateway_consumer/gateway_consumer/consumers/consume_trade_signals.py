from common_models import TradeSignal
from common_models.logger import get_logger
from common_models.kafka_factory import create_consumer
from google.protobuf.json_format import MessageToDict
import json

logger = get_logger("gateway-consumer")

KAFKA_TOPIC = "trade_signals"
KAFKA_GROUP_ID = "gateway-group"


async def consume_trade_signals(manager):
    """
    Consumer for the 'trade_signals' topic.
    Decodes Protobuf TradeSignal binaries → JSON and broadcasts to all
    connected WebSocket clients via the ConnectionManager.
    """
    consumer = await create_consumer(
        topic=KAFKA_TOPIC,
        group_id=KAFKA_GROUP_ID,
        value_deserializer=lambda m: TradeSignal.FromString(m),
    )

    if not consumer:
        logger.error("Failed to create Kafka consumer for 'trade_signals'. Aborting.")
        return

    try:
        async for msg in consumer:
            signal: TradeSignal = msg.value
            signal_json = json.dumps(MessageToDict(signal))
            logger.info(f"Broadcasting signal → {signal.algorithm} on {signal.symbol}")
            await manager.broadcast(signal_json)

    except Exception as e:
        logger.error(f"Error processing trade signal: {e}")
    finally:
        await consumer.stop()
        logger.info("'trade_signals' consumer stopped cleanly.")
