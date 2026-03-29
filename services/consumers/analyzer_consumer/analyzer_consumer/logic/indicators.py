import pandas as pd
import numpy as np
from datetime import datetime, time

def is_in_kill_zone(timestamp_str: str) -> bool:
    """
    Checks if a given timestamp (ISO string) falls within 
    London or New York Kill Zones (EST/UTC relative).
    London: 02:00 - 05:00 EST
    New York: 07:00 - 10:00 EST
    """
    ts = datetime.fromisoformat(timestamp_str)
    # Simplified UTC check (assuming server is in UTC or adjusted for EST)
    # EST is typically UTC-5
    # London Kill Zone (02-05 EST) -> 07:00 - 10:00 UTC
    # NY Kill Zone (07-10 EST) -> 12:00 - 15:00 UTC
    
    current_time = ts.time()
    
    london_start = time(7, 0)
    london_end = time(10, 0)
    ny_start = time(12, 0)
    ny_end = time(15, 0)
    
    return (london_start <= current_time <= london_end) or \
           (ny_start <= current_time <= ny_end)

def calculate_rsi(prices: list[float], period: int = 14) -> float:
    """Standard RSI calculation using pandas."""
    if len(prices) < period + 1:
        return 50.0 # Neutral if not enough data
    
    series = pd.Series(prices)
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    return 100 - (100 / (1 + rs.iloc[-1]))

def detect_swing_points(highs: list[float], lows: list[float], window: int = 5):
    """
    Identifies if the middle point is a Swing High or Swing Low 
    within a lookback window.
    """
    if len(highs) < window:
        return None, None
    
    # Check for Swing High (fractal high)
    is_swing_high = highs[-3] > highs[-4] and highs[-3] > highs[-5] and \
                    highs[-3] > highs[-2] and highs[-3] > highs[-1]
                    
    # Check for Swing Low (fractal low)
    is_swing_low = lows[-3] < lows[-4] and lows[-3] < lows[-5] and \
                   lows[-3] < lows[-2] and lows[-3] < lows[-1]
                   
    return is_swing_high, is_swing_low
