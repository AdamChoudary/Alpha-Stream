from common_models import TradeTick
from common_models.logger import get_logger
from common_models.kafka_factory import create_consumer

logger = get_logger("aggregator-consumer")

KAFKA_TOPIC = "raw_ticks"
KAFKA_GROUP_ID = "aggregator-group"

# In-memory OHLC accumulator
active_candles: dict = {}


async def consume_raw_ticks():
    """
    Consumer for the 'raw_ticks' topic.
    Decodes Protobuf TradeTick binaries and aggregates them into OHLC candles.
    """
    from datetime import datetime

    consumer = await create_consumer(
        topic=KAFKA_TOPIC,
        group_id=KAFKA_GROUP_ID,
        value_deserializer=lambda m: TradeTick.FromString(m),
    )

    if not consumer:
        logger.error("Failed to create Kafka consumer for 'raw_ticks'. Aborting.")
        return

    try:
        async for msg in consumer:
            tick: TradeTick = msg.value
            symbol = tick.symbol
            tick_time = datetime.fromisoformat(tick.timestamp)
            minute_start = tick_time.replace(second=0, microsecond=0)

            if symbol not in active_candles:
                active_candles[symbol] = {
                    "time": minute_start,
                    "open": tick.price, "high": tick.price,
                    "low": tick.price, "close": tick.price,
                    "volume": tick.quantity,
                }
            else:
                c = active_candles[symbol]
                if minute_start > c["time"]:
                    logger.info(
                        f"Candle Complete → {symbol} "
                        f"O:{c['open']:.2f} C:{c['close']:.2f}"
                    )
                    # TODO: Forward to aggregator_producer to push to 'kline_1m'
                    active_candles[symbol] = {
                        "time": minute_start,
                        "open": tick.price, "high": tick.price,
                        "low": tick.price, "close": tick.price,
                        "volume": tick.quantity,
                    }
                else:
                    c["high"] = max(c["high"], tick.price)
                    c["low"] = min(c["low"], tick.price)
                    c["close"] = tick.price
                    c["volume"] += tick.quantity

    except Exception as e:
        logger.error(f"Error processing tick message: {e}")
    finally:
        await consumer.stop()
        logger.info("'raw_ticks' consumer stopped cleanly.")
