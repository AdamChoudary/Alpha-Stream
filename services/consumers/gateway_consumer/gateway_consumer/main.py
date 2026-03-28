import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from gateway_consumer.consumers.consume_trade_signals import consume_trade_signals
from common_models.logger import get_logger
from common_models.database import get_db, close_db

logger = get_logger("gateway-consumer")


# -------------------------------------------------------
# WebSocket connection manager
# -------------------------------------------------------
class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)
        logger.info(f"Client connected. Total: {len(self.active)}")

    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)
        logger.info(f"Client disconnected. Total: {len(self.active)}")

    async def broadcast(self, message: str):
        for ws in list(self.active):
            try:
                await ws.send_text(message)
            except Exception:
                self.disconnect(ws)


manager = ConnectionManager()


# -------------------------------------------------------
# FastAPI Lifespan (reference-matched pattern)
# -------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Gateway Consumer starting up...")
    loop = asyncio.get_event_loop()
    tasks = [
        loop.create_task(consume_trade_signals(manager)),
    ]
    yield
    for task in tasks:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
    await close_db()
    logger.info("Gateway Consumer shutdown complete.")


app = FastAPI(
    title="AlphaStream — Gateway Consumer",
    version="1.0.0",
    lifespan=lifespan,
)


# -------------------------------------------------------
# WebSocket: Live Signal Streaming
# -------------------------------------------------------
@app.websocket("/ws/signals")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# -------------------------------------------------------
# REST: Historical Signal Query from MongoDB
# -------------------------------------------------------
@app.get("/signals/history")
async def get_signal_history(limit: int = 50):
    """Returns the last N trade signals stored in MongoDB."""
    db = get_db()
    signals = await db["trade_signals"].find(
        {}, {"_id": 0}
    ).sort("saved_at", -1).limit(limit).to_list(length=limit)
    return {"count": len(signals), "signals": signals}


@app.get("/health")
def health():
    return {"status": "alive", "service": "gateway-consumer"}
