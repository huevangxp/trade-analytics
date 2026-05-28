# ==========================================
# indicators.py - Technical Indicators
# RSI, MACD, EMA/SMA, Bollinger Bands, S/R
# ==========================================

import pandas as pd
import numpy as np
from config import *


# ============================================================
# 1. RSI
# ============================================================
def calculate_rsi(close: pd.Series, period: int = RSI_PERIOD) -> pd.Series:
    delta = close.diff()
    gain  = delta.clip(lower=0)
    loss  = (-delta).clip(lower=0)

    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()

    rs  = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)


def rsi_status(value: float) -> str:
    if value >= RSI_OVERBOUGHT:
        return f"OVERBOUGHT ({value:.1f})"
    elif value <= RSI_OVERSOLD:
        return f"OVERSOLD ({value:.1f})"
    elif value >= 60:
        return f"BULLISH ({value:.1f})"
    elif value <= 40:
        return f"BEARISH ({value:.1f})"
    else:
        return f"NEUTRAL ({value:.1f})"


# ============================================================
# 2. MACD
# ============================================================
def calculate_macd(close: pd.Series,
                   fast:   int = MACD_FAST,
                   slow:   int = MACD_SLOW,
                   signal: int = MACD_SIGNAL):
    ema_fast    = close.ewm(span=fast,   adjust=False).mean()
    ema_slow    = close.ewm(span=slow,   adjust=False).mean()
    macd_line   = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram   = macd_line - signal_line
    return macd_line, signal_line, histogram


def macd_summary(macd_line: pd.Series, signal_line: pd.Series, histogram: pd.Series) -> dict:
    m  = macd_line.iloc[-1]
    s  = signal_line.iloc[-1]
    h  = histogram.iloc[-1]
    ph = histogram.iloc[-2]
    mc = m > s
    pc = macd_line.iloc[-2] > signal_line.iloc[-2]

    if mc and not pc:
        cross = "🔵 BULLISH CROSSOVER (ຊື້)"
    elif not mc and pc:
        cross = "🔴 BEARISH CROSSOVER (ຂາຍ)"
    elif mc:
        cross = "🟢 BULLISH"
    else:
        cross = "🔴 BEARISH"

    momentum = "⬆️ ເພີ່ມຂຶ້ນ" if h > ph else "⬇️ ຫຼຸດລົງ"

    return {
        "macd":           m,
        "signal":         s,
        "histogram":      h,
        "prev_histogram": ph,
        "above_signal":   mc,
        "prev_above":     pc,
        "crossover_text": cross,
        "momentum_text":  momentum,
    }


# ============================================================
# 3. Moving Averages
# ============================================================
def calculate_ema(close: pd.Series, period: int) -> pd.Series:
    return close.ewm(span=period, adjust=False).mean()


def calculate_sma(close: pd.Series, period: int) -> pd.Series:
    return close.rolling(window=period).mean()


def ma_summary(close: pd.Series) -> dict:
    price  = close.iloc[-1]
    ema20  = calculate_ema(close, EMA_FAST).iloc[-1]
    ema50  = calculate_ema(close, EMA_MID).iloc[-1]
    ema200 = calculate_ema(close, EMA_SLOW).iloc[-1]
    sma20  = calculate_sma(close, 20).iloc[-1]
    sma50  = calculate_sma(close, 50).iloc[-1]

    def pos(val): return "ເທິງ ✅" if price > val else "ລຸ່ມ ❌"
    def cross(a, b): return "🟢 BULLISH" if a > b else "🔴 BEARISH"

    return {
        "price":          price,
        "ema20":          ema20,
        "ema50":          ema50,
        "ema200":         ema200,
        "sma20":          sma20,
        "sma50":          sma50,
        "vs_ema20":       pos(ema20),
        "vs_ema50":       pos(ema50),
        "vs_ema200":      pos(ema200),
        "ema20_50":       cross(ema20, ema50),
        "ema50_200":      cross(ema50, ema200),
        "above_ema20":    price > ema20,
        "above_ema50":    price > ema50,
        "above_ema200":   price > ema200,
        "golden_cross":   ema20 > ema50 > ema200,
        "death_cross":    ema20 < ema50 < ema200,
    }


# ============================================================
# 4. Bollinger Bands
# ============================================================
def calculate_bb(close: pd.Series, period: int = BB_PERIOD, std: float = BB_STD):
    mid   = close.rolling(window=period).mean()
    sigma = close.rolling(window=period).std()
    upper = mid + sigma * std
    lower = mid - sigma * std
    return upper, mid, lower


def bb_summary(close: pd.Series) -> dict:
    upper, mid, lower = calculate_bb(close)
    price = close.iloc[-1]
    u = upper.iloc[-1]
    m = mid.iloc[-1]
    l = lower.iloc[-1]

    width_pct = (u - l) / m * 100 if m != 0 else 0
    pct_b     = (price - l) / (u - l) * 100 if (u - l) != 0 else 50

    if price > u:
        position = "ເທິງ Upper Band 🔴 (Overbought)"
        bias = "BEARISH"
    elif price < l:
        position = "ລຸ່ມ Lower Band 🟢 (Oversold)"
        bias = "BULLISH"
    elif price > m:
        position = "Upper Half 🟡"
        bias = "SLIGHTLY BULLISH"
    else:
        position = "Lower Half 🟡"
        bias = "SLIGHTLY BEARISH"

    return {
        "upper":     u,
        "middle":    m,
        "lower":     l,
        "price":     price,
        "width_pct": width_pct,
        "pct_b":     pct_b,
        "position":  position,
        "bias":      bias,
        "squeeze":   width_pct < 2.0,   # Low volatility squeeze
    }


# ============================================================
# 5. Support & Resistance
# ============================================================
def find_support_resistance(high: pd.Series, low: pd.Series,
                             swing: int = SR_SWING_PERIOD,
                             max_levels: int = SR_MAX_LEVELS) -> tuple[list, list]:
    pivots = []

    for i in range(swing, len(high) - swing):
        window_high = high.iloc[i - swing: i + swing + 1]
        window_low  = low.iloc[i  - swing: i + swing + 1]

        if high.iloc[i] == window_high.max():
            pivots.append(("R", high.iloc[i]))
        if low.iloc[i] == window_low.min():
            pivots.append(("S", low.iloc[i]))

    if not pivots:
        return [], []

    # Cluster nearby levels
    levels = sorted([p[1] for p in pivots])
    clusters = []
    group = [levels[0]]

    for lv in levels[1:]:
        if (lv - group[-1]) / group[-1] <= SR_TOLERANCE:
            group.append(lv)
        else:
            clusters.append(np.mean(group))
            group = [lv]
    clusters.append(np.mean(group))

    current = (high.iloc[-1] + low.iloc[-1]) / 2
    support    = sorted([c for c in clusters if c < current], reverse=True)[:max_levels]
    resistance = sorted([c for c in clusters if c > current])[:max_levels]

    return support, resistance


# ============================================================
# 6. Master: analyze full dataframe
# ============================================================
def analyze_df(df: pd.DataFrame) -> dict | None:
    if df is None or len(df) < 210:
        return None

    close = df['close']
    high  = df['high']
    low   = df['low']

    rsi_series              = calculate_rsi(close)
    macd_line, sig, hist    = calculate_macd(close)

    return {
        "candle": {
            "open":   df['open'].iloc[-1],
            "high":   high.iloc[-1],
            "low":    low.iloc[-1],
            "close":  close.iloc[-1],
            "volume": df.get('tick_volume', pd.Series([0])).iloc[-1],
        },
        "rsi_value":  rsi_series.iloc[-1],
        "rsi_text":   rsi_status(rsi_series.iloc[-1]),
        "macd":       macd_summary(macd_line, sig, hist),
        "ma":         ma_summary(close),
        "bb":         bb_summary(close),
        "sr":         find_support_resistance(high, low),
    }


# ============================================================
# 7. Timeframe Score  (quick scalar  -100 … +100)
# ============================================================
def score_timeframe(data: dict) -> int:
    """Returns a simple score: positive = bullish, negative = bearish"""
    score = 0

    # RSI
    rsi = data["rsi_value"]
    if rsi < RSI_OVERSOLD:
        score += 20
    elif rsi > RSI_OVERBOUGHT:
        score -= 20
    elif rsi > 55:
        score += 10
    elif rsi < 45:
        score -= 10

    # MACD
    macd = data["macd"]
    if macd["above_signal"]:
        score += 15
    else:
        score -= 15
    if macd["histogram"] > macd["prev_histogram"]:
        score += 5
    else:
        score -= 5

    # Moving Average
    ma = data["ma"]
    if ma["above_ema200"]:
        score += 20
    else:
        score -= 20
    if ma["above_ema50"]:
        score += 10
    else:
        score -= 10
    if ma["above_ema20"]:
        score += 5
    else:
        score -= 5

    # Bollinger Bands
    bb = data["bb"]
    if "Oversold" in bb["position"]:
        score += 15
    elif "Overbought" in bb["position"]:
        score -= 15
    elif "Upper Half" in bb["position"]:
        score += 5
    else:
        score -= 5

    return max(-100, min(100, score))
