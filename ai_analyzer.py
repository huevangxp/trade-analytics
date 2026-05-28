# ==========================================
# ai_analyzer.py - Claude AI Signal Generator
# ==========================================

import json
import os
import anthropic
from config import AI_MODEL, AI_MAX_TOKENS, SYMBOL


def build_prompt(multi_tf: dict, current_price: float) -> str:
    """Compile multi-timeframe indicator data into a detailed prompt"""
    lines = [
        f"ທ່ານເປັນ Expert Gold Trader ທີ່ມີປະສົບການ 20+ ປີ.",
        f"ວິເຄາະ {SYMBOL} (Gold) ຕອນນີ້ທີ່ລາຄາ ${current_price:,.2f}",
        f"",
        f"ຂໍ້ມູນ Technical Analysis ຈາກ {len(multi_tf)} Timeframes:",
        "=" * 60,
    ]

    tf_order = ["M15", "H1", "H4", "D1"]
    tf_labels = {"M15": "15 ນາທີ", "H1": "1 ຊົ່ວໂມງ", "H4": "4 ຊົ່ວໂມງ", "D1": "Daily"}

    for tf in tf_order:
        data = multi_tf.get(tf)
        if data is None:
            continue

        lines.append(f"\n[{tf}] {tf_labels.get(tf, tf)}")
        lines.append("-" * 40)

        c = data["candle"]
        lines.append(f"OHLC: O={c['open']:.2f}  H={c['high']:.2f}  L={c['low']:.2f}  C={c['close']:.2f}")

        # RSI
        lines.append(f"RSI(14): {data['rsi_text']}")

        # MACD
        m = data["macd"]
        lines.append(f"MACD: {m['crossover_text']}  |  Momentum: {m['momentum_text']}")
        lines.append(f"  Line={m['macd']:.4f}  Signal={m['signal']:.4f}  Hist={m['histogram']:.4f}")

        # MA
        ma = data["ma"]
        lines.append(f"Moving Averages:")
        lines.append(f"  EMA20={ma['ema20']:.2f} ({ma['vs_ema20']})")
        lines.append(f"  EMA50={ma['ema50']:.2f} ({ma['vs_ema50']})")
        lines.append(f"  EMA200={ma['ema200']:.2f} ({ma['vs_ema200']})")
        lines.append(f"  Trend: EMA20/EMA50={ma['ema20_50']}  EMA50/EMA200={ma['ema50_200']}")
        if ma["golden_cross"]:
            lines.append(f"  ⭐ GOLDEN CROSS ກ່ຽວຢູ່!")
        if ma["death_cross"]:
            lines.append(f"  ☠️  DEATH CROSS ກ່ຽວຢູ່!")

        # BB
        bb = data["bb"]
        lines.append(f"Bollinger Bands (20,2):")
        lines.append(f"  Upper={bb['upper']:.2f}  Mid={bb['middle']:.2f}  Lower={bb['lower']:.2f}")
        lines.append(f"  ຕຳແໜ່ງລາຄາ: {bb['position']}")
        lines.append(f"  Width={bb['width_pct']:.2f}%  %B={bb['pct_b']:.1f}%")
        if bb["squeeze"]:
            lines.append(f"  ⚠️  BB SQUEEZE — ກ່ຽວຈະ Breakout!")

        # S/R
        support, resistance = data["sr"]
        if resistance:
            r_str = "  |  ".join([f"${r:.2f}" for r in resistance[:3]])
            lines.append(f"Resistance: {r_str}")
        if support:
            s_str = "  |  ".join([f"${s:.2f}" for s in support[:3]])
            lines.append(f"Support:    {s_str}")

    lines += [
        "",
        "=" * 60,
        "ກະລຸນາວິເຄາະ ແລະ ຕອບໃນຮູບແບບ JSON ດັ່ງນີ້ (ບໍ່ຕ້ອງໃສ່ markdown):",
        "",
        "{",
        '  "signal": "BUY" | "SELL" | "HOLD",',
        '  "confidence": <0-100>,',
        '  "entry_price": <number>,',
        '  "entry_zone": {"min": <number>, "max": <number>},',
        '  "stop_loss": <number>,',
        '  "take_profit_1": <number>,',
        '  "take_profit_2": <number>,',
        '  "take_profit_3": <number>,',
        '  "risk_reward_ratio": <number>,',
        '  "timeframe_bias": {',
        '    "M15": "BULLISH"|"BEARISH"|"NEUTRAL",',
        '    "H1":  "BULLISH"|"BEARISH"|"NEUTRAL",',
        '    "H4":  "BULLISH"|"BEARISH"|"NEUTRAL",',
        '    "D1":  "BULLISH"|"BEARISH"|"NEUTRAL"',
        '  },',
        '  "key_levels": {',
        '    "strong_support":    [<numbers>],',
        '    "strong_resistance": [<numbers>]',
        '  },',
        '  "market_sentiment": "BULLISH"|"BEARISH"|"NEUTRAL",',
        '  "best_timeframe": "M15"|"H1"|"H4"|"D1",',
        '  "reasoning": "<ອະທິບາຍຫຍໍ້ 3-5 ປະໂຫຍກ>",',
        '  "risks": "<ຄວາມສ່ຽງຫຼັກທີ່ຕ້ອງລະວັງ>"',
        "}",
    ]

    return "\n".join(lines)


def get_ai_signal(multi_tf: dict, current_price: float) -> dict:
    """Call Claude API and return parsed trading signal"""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "❌ ບໍ່ພົບ ANTHROPIC_API_KEY — ກວດສອບໄຟລ໌ .env ຂອງທ່ານ"
        )

    client = anthropic.Anthropic(api_key=api_key)
    prompt = build_prompt(multi_tf, current_price)

    response = client.messages.create(
        model=AI_MODEL,
        max_tokens=AI_MAX_TOKENS,
        system=(
            "You are a professional gold trading analyst. "
            "Respond ONLY with valid JSON — no markdown, no code blocks, no extra text."
        ),
        messages=[{"role": "user", "content": prompt}],
    )

    raw_text = response.content[0].text.strip()

    # Strip markdown fences if present
    if raw_text.startswith("```"):
        parts = raw_text.split("```")
        raw_text = parts[1] if len(parts) > 1 else raw_text
        if raw_text.startswith("json"):
            raw_text = raw_text[4:].strip()

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        # Return partial info
        return {
            "signal":     "HOLD",
            "confidence": 0,
            "reasoning":  raw_text,
            "_parse_error": True,
        }
