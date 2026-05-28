# ==========================================
# mt5_connector.py - MT5 Data Connector
# Supports MT5 (Windows) + yfinance fallback
# ==========================================

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from config import SYMBOL, SYMBOL_YFINANCE, BARS_COUNT

# ---- Try to import MetaTrader5 ----
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False

# ---- yfinance fallback ----
try:
    import yfinance as yf
    YF_AVAILABLE = True
except ImportError:
    YF_AVAILABLE = False


# Timeframe mapping for MT5
MT5_TIMEFRAMES = {
    "M1":  1,
    "M5":  5,
    "M15": 15,
    "M30": 30,
    "H1":  16385,
    "H4":  16388,
    "D1":  16408,
}

# yfinance interval mapping
YF_INTERVALS = {
    "M15": ("15m",  "7d"),
    "H1":  ("1h",   "60d"),
    "H4":  ("1h",   "60d"),   # will resample to 4H
    "D1":  ("1d",   "2y"),
}


class MT5Connector:
    """Connects to MetaTrader5 or falls back to yfinance for data"""

    def __init__(self):
        self.connected = False
        self.using_mt5  = False
        self.using_yf   = False

    # --------------------------------------------------
    # Public: connect
    # --------------------------------------------------
    def connect(self) -> bool:
        if MT5_AVAILABLE:
            return self._connect_mt5()
        elif YF_AVAILABLE:
            print("⚠️  MetaTrader5 ບໍ່ພົບ — ໃຊ້ yfinance ແທນ (Demo Mode)")
            self.connected = True
            self.using_yf  = True
            return True
        else:
            print("❌ ບໍ່ພົບທັງ MetaTrader5 ແລະ yfinance. ກວດສອບ requirements.txt")
            return False

    def _connect_mt5(self) -> bool:
        if not mt5.initialize():
            print(f"⚠️  MT5 initialize ລົ້ມເຫລວ: {mt5.last_error()}")
            if YF_AVAILABLE:
                print("   ສະຫຼັບໃຊ້ yfinance (Demo Mode)")
                self.connected = True
                self.using_yf  = True
                return True
            return False
        self.connected = True
        self.using_mt5 = True
        info = mt5.terminal_info()
        print(f"✅ ເຊື່ອມຕໍ່ MT5 ສຳເລັດ — {info.name if info else 'MetaTrader5'}")
        return True

    # --------------------------------------------------
    # Public: disconnect
    # --------------------------------------------------
    def disconnect(self):
        if self.using_mt5 and MT5_AVAILABLE:
            mt5.shutdown()
        self.connected = False

    # --------------------------------------------------
    # Public: get_ohlcv
    # --------------------------------------------------
    def get_ohlcv(self, timeframe: str, bars: int = BARS_COUNT) -> pd.DataFrame | None:
        if not self.connected:
            return None
        if self.using_mt5:
            return self._fetch_mt5(timeframe, bars)
        else:
            return self._fetch_yf(timeframe, bars)

    # --------------------------------------------------
    # MT5 data fetch
    # --------------------------------------------------
    def _fetch_mt5(self, timeframe: str, bars: int) -> pd.DataFrame | None:
        tf_val = MT5_TIMEFRAMES.get(timeframe)
        if tf_val is None:
            print(f"❌ Timeframe '{timeframe}' ບໍ່ຮອງຮັບ")
            return None

        # Use the integer to get the proper TIMEFRAME_ constant
        tf_const = getattr(mt5, f"TIMEFRAME_{timeframe}", tf_val)
        rates = mt5.copy_rates_from_pos(SYMBOL, tf_const, 0, bars)
        if rates is None or len(rates) == 0:
            print(f"❌ ດຶງຂໍ້ມູນ {timeframe} ລົ້ມເຫລວ: {mt5.last_error()}")
            return None

        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        df.rename(columns={'real_volume': 'volume'}, inplace=True)
        return df[['open', 'high', 'low', 'close', 'tick_volume', 'volume']].copy()

    # --------------------------------------------------
    # yfinance data fetch (fallback / demo mode)
    # --------------------------------------------------
    def _fetch_yf(self, timeframe: str, bars: int) -> pd.DataFrame | None:
        interval, period = YF_INTERVALS.get(timeframe, ("1h", "60d"))
        try:
            ticker = yf.Ticker(SYMBOL_YFINANCE)
            df = ticker.history(period=period, interval=interval, auto_adjust=True)

            if df.empty:
                print(f"❌ yfinance: ບໍ່ມີຂໍ້ມູນ {timeframe}")
                return None

            df.index = pd.to_datetime(df.index)
            df.columns = [c.lower() for c in df.columns]
            df = df[['open', 'high', 'low', 'close', 'volume']].copy()
            df['tick_volume'] = df['volume']

            # Resample H4 from H1
            if timeframe == "H4":
                df = df.resample('4h').agg({
                    'open':        'first',
                    'high':        'max',
                    'low':         'min',
                    'close':       'last',
                    'volume':      'sum',
                    'tick_volume': 'sum',
                }).dropna()

            return df.tail(bars)

        except Exception as e:
            print(f"❌ yfinance error ({timeframe}): {e}")
            return None

    # --------------------------------------------------
    # Helper: current price
    # --------------------------------------------------
    def get_current_price(self) -> float | None:
        if self.using_mt5 and MT5_AVAILABLE:
            tick = mt5.symbol_info_tick(SYMBOL)
            return (tick.bid + tick.ask) / 2 if tick else None
        if self.using_yf and YF_AVAILABLE:
            try:
                t = yf.Ticker(SYMBOL_YFINANCE)
                return t.fast_info['lastPrice']
            except Exception:
                return None
        return None
