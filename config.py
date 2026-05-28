# ==========================================
# config.py - Trading Analyzer Configuration
# ==========================================

# ---- Symbol Settings ----
SYMBOL = "XAUUSD"           # Gold
SYMBOL_YFINANCE = "GC=F"    # Gold Futures (fallback)

# ---- Timeframes to Analyze ----
TIMEFRAMES = ["M15", "H1", "H4", "D1"]

TIMEFRAME_LABELS = {
    "M15": "15 ນາທີ (M15)",
    "H1":  "1 ຊົ່ວໂມງ (H1)",
    "H4":  "4 ຊົ່ວໂມງ (H4)",
    "D1":  "Daily (D1)",
}

BARS_COUNT = 500   # Number of candles to fetch

# ---- RSI Settings ----
RSI_PERIOD      = 14
RSI_OVERBOUGHT  = 70
RSI_OVERSOLD    = 30

# ---- MACD Settings ----
MACD_FAST   = 12
MACD_SLOW   = 26
MACD_SIGNAL = 9

# ---- Moving Averages ----
EMA_FAST   = 20
EMA_MID    = 50
EMA_SLOW   = 200

# ---- Bollinger Bands ----
BB_PERIOD = 20
BB_STD    = 2.0

# ---- Support / Resistance ----
SR_SWING_PERIOD = 10    # Bars each side for pivot detection
SR_TOLERANCE    = 0.003 # 0.3% tolerance for clustering Gold levels
SR_MAX_LEVELS   = 5     # Max support/resistance levels to return

# ---- AI Model ----
AI_MODEL     = "claude-sonnet-4-20250514"
AI_MAX_TOKENS = 2048
