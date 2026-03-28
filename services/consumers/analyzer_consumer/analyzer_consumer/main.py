import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI

from analyzer_consumer.consumers.consume_kline_1m import consume_kline_1m
from common_models.logger import get_logger

logger = get_logger("analyzer-consumer")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Analyzer Consumer starting up...")
    loop = asyncio.get_event_loop()
    tasks = [
        loop.create_task(consume_kline_1m()),
    ]
    yield
    for task in tasks:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
    logger.info("Analyzer Consumer shutdown complete.")


app = FastAPI(
    title="AlphaStream — Analyzer Consumer",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {"status": "alive", "service": "analyzer-consumer"}
