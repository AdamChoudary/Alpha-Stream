import asyncio
from aiokafka import AIOKafkaConsumer
from common_models.logger import get_logger
from common_models.config import settings

logger = get_logger("kafka-consumer-factory")

MAX_RETRIES = 5
RETRY_INTERVAL = 10


async def create_consumer(topic: str, group_id: str, value_deserializer=None) -> AIOKafkaConsumer | None:
    """
    Reusable Kafka consumer factory with retry logic.
    Retries up to MAX_RETRIES times with RETRY_INTERVAL seconds between attempts.
    Returns None if all retries fail — service logs the error and skips gracefully.
    """
    retries = 0
    kwargs = dict(
        bootstrap_servers=settings.kafka_broker,
        group_id=group_id,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        auto_commit_interval_ms=5000,
    )
    if value_deserializer:
        kwargs["value_deserializer"] = value_deserializer

    while retries < MAX_RETRIES:
        try:
            consumer = AIOKafkaConsumer(topic, **kwargs)
            await consumer.start()
            logger.info(f"Consumer for topic '{topic}' started successfully (group: {group_id}).")
            return consumer
        except Exception as e:
            retries += 1
            logger.error(
                f"Error starting consumer for topic '{topic}', "
                f"retry {retries}/{MAX_RETRIES}: {e}"
            )
            if retries < MAX_RETRIES:
                await asyncio.sleep(RETRY_INTERVAL)
            else:
                logger.error(f"Max retries reached. Could not start consumer for topic '{topic}'.")
                return None
