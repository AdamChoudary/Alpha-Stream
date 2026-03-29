from common_models import Candle
from analyzer_consumer.logic.indicators import is_in_kill_zone

def detect_fvg(candles: list[Candle]) -> dict | None:
    """
    Detects a Fair Value Gap (FVG) in the last 3 candles.
    A Bullish FVG occurs when the low of candle 3 is greater than the high of candle 1.
    A Bearish FVG occurs when the high of candle 3 is lower than the low of candle 1.
    """
    if len(candles) < 3:
        return None
        
    c1, c2, c3 = candles[-3], candles[-2], candles[-1]
    
    # Bullish FVG (Gap Up)
    if c3.low_price > c1.high_price:
        gap_size = c3.low_price - c1.high_price
        # Check for significant displacement (Candle 2 must be large/energetic)
        body_size = abs(c2.close_price - c2.open_price)
        if body_size > (gap_size * 0.5): # Heuristic for displacement
            return {
                "type": "BULLISH_FVG",
                "top": c3.low_price,
                "bottom": c1.high_price,
                "displacement": body_size,
                "in_kill_zone": is_in_kill_zone(c3.timestamp)
            }
            
    # Bearish FVG (Gap Down)
    if c3.high_price < c1.low_price:
        gap_size = c1.low_price - c3.high_price
        body_size = abs(c2.close_price - c2.open_price)
        if body_size > (gap_size * 0.5):
            return {
                "type": "BEARISH_FVG",
                "top": c1.low_price,
                "bottom": c3.high_price,
                "displacement": body_size,
                "in_kill_zone": is_in_kill_zone(c3.timestamp)
            }
            
    return None

def detect_mss(candles: list[Candle], swing_highs: list[float], swing_lows: list[float]) -> dict | None:
    """
    Detects a Market Structure Shift (MSS).
    Occurs when price closes above a recent Swing High (Bullish) 
    or below a recent Swing Low (Bearish).
    """
    if not candles:
        return None
        
    latest = candles[-1]
    
    # Bullish MSS
    if swing_highs and latest.close_price > max(swing_highs[-3:]):
        return {
            "type": "BULLISH_MSS",
            "level": max(swing_highs[-3:]),
            "timestamp": latest.timestamp
        }
        
    # Bearish MSS
    if swing_lows and latest.close_price < min(swing_lows[-3:]):
        return {
            "type": "BEARISH_MSS",
            "level": min(swing_lows[-3:]),
            "timestamp": latest.timestamp
        }
        
    return None
