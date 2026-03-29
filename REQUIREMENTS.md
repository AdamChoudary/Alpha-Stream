# ICT Algorithmic Requirements — AlphaStream

This document defines the core technical requirements for the ICT (Inner Circle Trader) analysis engine.

## 1. Core Patterns

### Fair Value Gap (FVG)
- **Definition**: A 3-candle sequence where there is an imbalance (gap) between the low of Candle 1 and the high of Candle 3 (for Bullish FVG), or the high of Candle 1 and the low of Candle 3 (for Bearish FVG).
- **Target Logic**:
    - Identify gaps in real-time.
    - Track if the gap is "open" or "filled" (mitigated).
    - Trigger signal when price returns to the FVG zone.

### Market Structure Shift (MSS)
- **Definition**: When price breaks a significant recent Swing High (Bullish MSS) or Swing Low (Bearish MSS) after a period of trend.
- **Target Logic**:
    - Maintain a history of Swing Highs/Lows.
    - Detect candle close above/below these levels.
    - Confirm with displacement (strong volume/large candles).

### Order Blocks (OB)
- **Definition**: The last "down" candle before a strong "up" move (Bullish) or the last "up" candle before a strong "down" move (Bearish).
- **Target Logic**:
    - Identify candles with high relative volume.
    - Draw zones based on the body of the OB candle.

## 2. Market Zones & Time
- **Liquidity Sweeps**: Detect when price takes out the High/Low of a previous session (e.g., London Low, Previous Day High) and immediately reverses.
- **Kill Zones**:
    - London Open (02:00 - 05:00 EST)
    - New York Open (07:00 - 10:00 EST)
    - London Close (10:00 - 12:00 EST)
- **Requirement**: Indicators should only trigger "High Probability" signals inside these time windows.

## 3. Indicators for Context
- **RSI/MACD**: Used as secondary confirmation of momentum.
- **PD Arrays**: Identify if the current price is in the "Premium" (upper 50%) or "Discount" (lower 50%) of a dealing range.

## 4. Signal Hierarchy
1. **Detection**: Identify pattern (e.g., FVG formed).
2. **Context**: Check if in Kill Zone + Discount/Premium.
3. **Trigger**: Price enters the zone.
4. **Output**: Protobuf `TradeSignal` broadcast to Kafka.
