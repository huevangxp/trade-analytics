# ⚡ XAUUSD Gold AI Trading Analyzer

ລະບົບວິເຄາະທອງ (XAUUSD) ດ້ວຍ Technical Indicators ຫຼາຍ Timeframe  
ແລ້ວໃຊ້ AI (Claude) ໃຫ້ສັນຍານ BUY / SELL / HOLD

---

## ✨ Features

| Feature | ລາຍລະອຽດ |
|---------|----------|
| 📊 Multi-Timeframe | M15, H1, H4, Daily |
| 📈 RSI | Overbought / Oversold Detection |
| 📉 MACD | Crossover + Momentum |
| 〰️ EMA/SMA | 20/50/200 Trend Analysis |
| 🎯 Bollinger Bands | Squeeze + Position |
| 🏔️ Support/Resistance | Swing High/Low Clustering |
| 🤖 AI Signal | Claude AI - Entry/SL/TP/RR |
| 🔄 Auto-refresh | ຕັ້ງໄລຍະ refresh ໄດ້ |

---

## 🖥️ Requirements

- **Python 3.11+**
- **Windows** ສຳລັບ MetaTrader5 (ຫຼື macOS/Linux ໃຊ້ yfinance Demo Mode)
- MetaTrader5 Terminal ຕ້ອງເປີດຢູ່

---

## ⚙️ Installation

```bash
# 1. Clone / ດາວໂຫຼດ project
cd gold_analyzer

# 2. ສ້າງ Virtual Environment (ແນະນຳ)
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # macOS/Linux

# 3. ຕິດຕັ້ງ packages
pip install -r requirements.txt

# 4. ຕັ້ງ API Key
copy .env.example .env      # Windows
# cp .env.example .env      # macOS/Linux
# ແກ້ໄຂ .env ໃສ່ ANTHROPIC_API_KEY ຂອງທ່ານ
```

---

## 🚀 ການໃຊ້ງານ

### ▶️ ວິເຄາະ 1 ຄັ້ງ (ທົ່ວໄປ)
```bash
python main.py
```

### 🔄 Auto-Refresh ທຸກ 5 ນາທີ
```bash
python main.py --loop 300
```

### 📊 ສະແດງ Indicators ເທົ່ານັ້ນ (ບໍ່ໃຊ້ AI / ບໍ່ຕ້ອງ API Key)
```bash
python main.py --no-ai
```

### ⏱️ ເລືອກ Timeframe ສະເພາະ
```bash
python main.py --tf H1 H4 D1
```

### 🔄 Auto-Refresh + ບໍ່ໃຊ້ AI
```bash
python main.py --loop 60 --no-ai
```

---

## 📊 ຕົວຢ່າງ Output

```
╔══════════════════════════════════════════════╗
║   ⚡ XAUUSD GOLD — AI Trading Analyzer ⚡    ║
╚══════════════════════════════════════════════╝
ເວລາ: 2025-01-15  14:30:00

  💰  ລາຄາປັດຈຸບັນ:  $2,025.50 USD

──────────────── 📊 15 ນາທີ (M15) ─────────────────
  RSI (14)       │ 65.20     │ 🟢 Bullish
  MACD           │ H=+0.0012 │ 🔵 BULLISH CROSSOVER
  EMA 20/50/200  │ ເທິງທັງໝົດ │ 🟢 Bullish
  Bollinger Bands│ Upper Half│ 🟡
  Resistance     │ $2,035 | $2,050
  Support        │ $2,015 | $2,000

──────────────── 🤖 AI Trading Signal ─────────────
  🟢  SIGNAL:  BUY   (Confidence: 82%)

  📍 Entry Zone:  $2,023 – $2,026
  🛑 Stop Loss:   $2,010  (-0.77%)
  🎯 Take Profit 1: $2,040  (+0.72%)
  🎯 Take Profit 2: $2,055  (+1.46%)
  🎯 Take Profit 3: $2,070  (+2.20%)
  ⚖️ Risk/Reward: 1 : 1.88
```

---

## 🗂️ ໂຄງສ້າງໄຟລ໌

```
gold_analyzer/
├── main.py           ← Entry point
├── config.py         ← ຕັ້ງຄ່າທັງໝົດ
├── mt5_connector.py  ← ດຶງຂໍ້ມູນ MT5 / yfinance
├── indicators.py     ← ຄຳນວນ RSI, MACD, EMA, BB, S/R
├── ai_analyzer.py    ← ສົ່ງຂໍ້ມູນໃຫ້ Claude AI
├── display.py        ← ສະແດງຜົນໃນ Terminal
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ ການປັບຄ່າ (config.py)

```python
SYMBOL        = "XAUUSD"     # ເໝາະສຳລັບ Forex ທຸກຊະນິດ
TIMEFRAMES    = ["M15", "H1", "H4", "D1"]
RSI_PERIOD    = 14
RSI_OVERBOUGHT = 70
MACD_FAST     = 12
MACD_SLOW     = 26
BB_PERIOD     = 20
BB_STD        = 2.0
```

---

## ⚠️ ຄຳເຕືອນ

> ລະບົບນີ້ເປັນເຄື່ອງມືຊ່ວຍວິເຄາະ **ບໍ່ແມ່ນ** ຄຳແນະນຳ  
> ການລົງທຶນ. ການ Trade ມີຄວາມສ່ຽງ ກວດສອບຂໍ້ມູນກ່ອນ  
> ຕັດສິນໃຈສະເໝີ.

---

## 🔑 ໄດ້ API Key ແນວໃດ?

1. ໄປທີ່ https://console.anthropic.com
2. ສ້າງ Account / Login
3. API Keys → Create Key
4. ໃສ່ໃນ `.env`:  `ANTHROPIC_API_KEY=sk-ant-...`
