import asyncio
from typing import Dict, List
from common_models import Candle, TradeSignal
from common_models.logger import get_logger
from common_models.kafka_factory import create_consumer
from common_models.database import get_db
from aiokafka import AIOKafkaProducer
from common_models.config import settings

from analyzer_consumer.logic.algorithms import detect_fvg, detect_mss
from analyzer_consumer.logic.indicators import detect_swing_points

logger = get_logger("analyzer-consumer")

KAFKA_TOPIC_IN = "kline_1m"
KAFKA_TOPIC_OUT = "trade_signals"
KAFKA_GROUP_ID = "analyzer-group"

# In-memory session state for pattern detection
# In production, this would be backed by Redis for persistence across restarts
symbol_state: Dict[str, Dict] = {}

async def process_candle(candle: Candle, producer: AIOKafkaProducer, db):
    """
    Core logic for a single candle update:
    1. Update symbol history
    2. Detect Swing Points
    3. Run FVG detection
    4. Run MSS detection
    5. Publish signals
    """
    symbol = candle.symbol
    if symbol not in symbol_state:
        symbol_state[symbol] = {
            "candles": [],
            "swing_highs": [],
            "swing_lows": []
        }
    
    state = symbol_state[symbol]
    state["candles"].append(candle)
    
    # Keep last 100 candles for analysis
    if len(state["candles"]) > 100:
        state["candles"].pop(0)
    
    # 1. Detect Swing Points (requires at least 5 candles)
    if len(state["candles"]) >= 5:
        highs = [c.high_price for c in state["candles"]]
        lows = [c.low_price for c in state["candles"]]
        is_sh, is_sl = detect_swing_points(highs, lows)
        
        if is_sh:
            state["swing_highs"].append(highs[-3])
            logger.info(f"[{symbol}] Created Swing High @ {highs[-3]}")
        if is_sl:
            state["swing_lows"].append(lows[-3])
            logger.info(f"[{symbol}] Created Swing Low @ {lows[-3]}")
            
        # Keep last 10 swing points
        state["swing_highs"] = state["swing_highs"][-10:]
        state["swing_lows"] = state["swing_lows"][-10:]

    # 2. Detect FVG (Requires 3 candles)
    fvg = detect_fvg(state["candles"])
    if fvg:
        logger.warning(f"🔥 [{symbol}] DETECTED {fvg['type']}! Zone: {fvg['bottom']:.2f} - {fvg['top']:.2f}")
        # Build Protobuf Signal
        signal = TradeSignal(
            symbol=symbol,
            algorithm=fvg["type"],
            direction="LONG" if "BULLISH" in fvg["type"] else "SHORT",
            entry_price=fvg["bottom"] if "BULLISH" in fvg["type"] else fvg["top"],
            confidence=0.85 if fvg["in_kill_zone"] else 0.6,
            timestamp=candle.timestamp
        )
        await producer.send_and_wait(KAFKA_TOPIC_OUT, signal.SerializeToString())
        
        # Persist to MongoDB
        await db["trade_signals"].insert_one({
            "symbol": symbol,
            "type": fvg["type"],
            "top": fvg["top"],
            "bottom": fvg["bottom"],
            "timestamp": candle.timestamp,
            "in_kill_zone": fvg["in_kill_zone"]
        })

    # 3. Detect MSS
    mss = detect_mss(state["candles"], state["swing_highs"], state["swing_lows"])
    if mss:
        logger.warning(f"⚡ [{symbol}] MARKET STRUCTURE SHIFT: {mss['type']} at {mss['level']:.2f}")
        signal = TradeSignal(
            symbol=symbol,
            algorithm=mss["type"],
            direction="LONG" if "BULLISH" in mss["type"] else "SHORT",
            entry_price=candle.close_price,
            confidence=0.9,
            timestamp=candle.timestamp
        )
        await producer.send_and_wait(KAFKA_TOPIC_OUT, signal.SerializeToString())

async def consume_kline_1m():
    """
    Main consumer loop for the analyzer service.
    """
    consumer = await create_consumer(
        topic=KAFKA_TOPIC_IN,
        group_id=KAFKA_GROUP_ID,
        value_deserializer=lambda m: Candle.FromString(m),
    )

    if not consumer:
        logger.error("Failed to start kline_1m consumer.")
        return

    # Native Producer to send signals to the next topic
    producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_broker)
    await producer.start()
    
    db = get_db()

    try:
        async for msg in consumer:
            candle: Candle = msg.value
            await process_candle(candle, producer, db)
    except Exception as e:
        logger.error(f"Consumer loop error: {e}")
    finally:
        await consumer.stop()
        await producer.stop()
        logger.info("Analyzer consumer and producer stopped.")
