import pytest
from common_models import Candle
from analyzer_consumer.logic.algorithms import detect_fvg

def test_detect_bullish_fvg():
    # Gap between Candle 1 High and Candle 3 Low
    candles = [
        Candle(symbol="BTCUSDT", open_price=100, high_price=105, low_price=95, close_price=104, timestamp="2024-01-01T10:00:00Z"),
        Candle(symbol="BTCUSDT", open_price=104, high_price=120, low_price=104, close_price=118, timestamp="2024-01-01T10:01:00Z"),
        Candle(symbol="BTCUSDT", open_price=118, high_price=125, low_price=110, close_price=122, timestamp="2024-01-01T10:02:00Z"),
    ]
    
    # C1 High = 105, C3 Low = 110. Gap = 5.0
    result = detect_fvg(candles)
    assert result is not None
    assert result["type"] == "BULLISH_FVG"
    assert result["bottom"] == 105.0
    assert result["top"] == 110.0

def test_no_fvg_overlap():
    candles = [
        Candle(symbol="BTCUSDT", high_price=110, low_price=90, timestamp="2024-01-01T10:00:00Z"),
        Candle(symbol="BTCUSDT", high_price=115, low_price=105, timestamp="2024-01-01T10:01:00Z"),
        Candle(symbol="BTCUSDT", high_price=120, low_price=108, timestamp="2024-01-01T10:02:00Z"),
    ]
    # C1 High = 110, C3 Low = 108. Overlap (110 > 108), so no FVG.
    result = detect_fvg(candles)
    assert result is None
