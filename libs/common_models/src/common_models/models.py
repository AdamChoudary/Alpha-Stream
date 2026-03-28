from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class TradeTick(BaseModel):
    """Raw trade data from an exchange."""
    symbol: str
    price: float
    quantity: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Candle(BaseModel):
    """Aggregated OHLCV candle for technical analysis."""
    symbol: str
    timeframe: str = "1m"
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TradeSignal(BaseModel):
    """Generated ICT / Algo trading signal."""
    symbol: str
    algorithm: str          # e.g., "ICT_BULLISH_FVG"
    direction: str          # "LONG" or "SHORT"
    confidence: float       # 0.0 to 1.0
    entry_price: float      
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # [NEW in Phase 7] AI Agent Analysis Context
    ai_thesis: Optional[str] = None
