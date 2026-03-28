from common_models import Candle
from common_models.logger import get_logger
from common_models.kafka_factory import create_consumer
from common_models.database import get_db

logger = get_logger("analyzer-consumer")

KAFKA_TOPIC = "kline_1m"
KAFKA_GROUP_ID = "analyzer-group"


async def consume_kline_1m():
    """
    Consumer for the 'kline_1m' topic.
    Decodes Protobuf Candle binaries, runs ICT algorithm hooks,
    and persists detected signals to MongoDB.
    """
    consumer = await create_consumer(
        topic=KAFKA_TOPIC,
        group_id=KAFKA_GROUP_ID,
        value_deserializer=lambda m: Candle.FromString(m),
    )

    if not consumer:
        logger.error("Failed to create Kafka consumer for 'kline_1m'. Aborting.")
        return

    db = get_db()

    try:
        async for msg in consumer:
            candle: Candle = msg.value
            logger.info(
                f"Consumed Candle → {candle.symbol} | "
                f"O:{candle.open_price:.2f} H:{candle.high_price:.2f} "
                f"L:{candle.low_price:.2f} C:{candle.close_price:.2f}"
            )

            # -------------------------------------------------------
            # HOOK: ICT Algorithm Engine
            # Plug detect_bullish_fvg(candles) and detect_bearish_fvg(candles) here
            # On detection → build signal dict → persist to MongoDB
            # -------------------------------------------------------

    except Exception as e:
        logger.error(f"Error processing candle message: {e}")
    finally:
        await consumer.stop()
        logger.info("'kline_1m' consumer stopped cleanly.")
