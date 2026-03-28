import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI

from aggregator_consumer.consumers.consume_raw_ticks import consume_raw_ticks
from common_models.logger import get_logger
from common_models.config import settings

logger = get_logger("aggregator-consumer")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Aggregator Consumer starting up...")
    loop = asyncio.get_event_loop()
    tasks = [
        loop.create_task(consume_raw_ticks()),
    ]
    yield
    for task in tasks:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
    logger.info("Aggregator Consumer shutdown complete.")


app = FastAPI(
    title="AlphaStream — Aggregator Consumer",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {"status": "alive", "service": "aggregator-consumer"}
