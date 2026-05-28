#!/usr/bin/env python3
# ==========================================
# main.py - XAUUSD Gold AI Trading Analyzer
# ==========================================
# ການໃຊ້ງານ:
#   python main.py               -- ວິເຄາະ 1 ຄັ້ງ
#   python main.py --loop 300    -- ວິເຄາະທຸກ 300 ວິນາທີ (5 ນາທີ)
#   python main.py --no-ai       -- ສະແດງ Indicators ເທົ່ານັ້ນ (ບໍ່ໃຊ້ AI)
# ==========================================

import sys
import time
import argparse
from dotenv import load_dotenv

from mt5_connector import MT5Connector
from indicators    import analyze_df, score_timeframe
from ai_analyzer   import get_ai_signal
from display       import (
    console, print_header, print_price,
    print_indicators, print_tf_scores,
    print_ai_result, print_footer
)
from config import TIMEFRAMES


# ---- Load .env ----
load_dotenv()


def parse_args():
    parser = argparse.ArgumentParser(description="XAUUSD Gold AI Trading Analyzer")
    parser.add_argument("--loop",   type=int, default=0,
                        help="Refresh interval in seconds (0 = run once)")
    parser.add_argument("--no-ai",  action="store_true",
                        help="Skip AI analysis (show indicators only)")
    parser.add_argument("--tf",     nargs="+",
                        default=["M15", "H1", "H4", "D1"],
                        help="Timeframes to analyze (default: M15 H1 H4 D1)")
    return parser.parse_args()


def run_analysis(connector: MT5Connector, timeframes: list, use_ai: bool):
    """Run one full analysis cycle"""

    # ---- Fetch data for all timeframes ----
    multi_tf_data = {}
    for tf in timeframes:
        df = connector.get_ohlcv(tf)
        if df is not None and len(df) >= 210:
            multi_tf_data[tf] = analyze_df(df)
        else:
            console.print(f"[yellow]⚠️  {tf}: ຂໍ້ມູນບໍ່ພຽງພໍ[/yellow]")
            multi_tf_data[tf] = None

    if not any(v is not None for v in multi_tf_data.values()):
        console.print("[red]❌ ບໍ່ໄດ້ຮັບຂໍ້ມູນ — ກວດສອບ MT5 / internet connection[/red]")
        return

    # ---- Current price ----
    current_price = connector.get_current_price()
    if current_price is None:
        # Fallback: use last close from any available timeframe
        for tf in ["M15", "H1", "H4", "D1"]:
            if multi_tf_data.get(tf):
                current_price = multi_tf_data[tf]["candle"]["close"]
                break

    # ---- Print Header + Price ----
    print_header()
    print_price(current_price)

    # ---- Print Indicators per Timeframe ----
    for tf in timeframes:
        data = multi_tf_data.get(tf)
        if data:
            print_indicators(tf, data)

    # ---- Timeframe Scores ----
    scores = {tf: score_timeframe(d) if d else None for tf, d in multi_tf_data.items()}
    print_tf_scores(scores)

    # ---- AI Analysis ----
    if use_ai:
        console.print("[bold cyan]🤖 ກຳລັງສົ່ງຂໍ້ມູນໄປ Claude AI... ກະລຸນາລໍຖ້າ...[/bold cyan]")
        console.print()
        try:
            ai_result = get_ai_signal(multi_tf_data, current_price)
            print_ai_result(ai_result, current_price)
        except EnvironmentError as e:
            console.print(f"[red]{e}[/red]")
            console.print("[yellow]ລອງໃຊ້ --no-ai ເພື່ອສະແດງແຕ່ Indicators[/yellow]")
        except Exception as e:
            console.print(f"[red]❌ AI Error: {e}[/red]")
    else:
        # Simple rule-based signal when AI is off
        avg_score = sum(s for s in scores.values() if s is not None)
        count     = sum(1 for s in scores.values() if s is not None)
        avg = avg_score / count if count else 0

        if avg > 25:
            rb_signal = "🟢 BUY  (Rule-Based)"
            rb_color  = "bright_green"
        elif avg < -25:
            rb_signal = "🔴 SELL (Rule-Based)"
            rb_color  = "bright_red"
        else:
            rb_signal = "🟡 HOLD (Rule-Based)"
            rb_color  = "yellow"

        console.print(f"[bold {rb_color}]📊 Rule-Based Signal: {rb_signal}  |  Average Score: {avg:+.1f}[/bold {rb_color}]")
        console.print()

    print_footer()


def main():
    args   = parse_args()
    use_ai = not args.no_ai

    # ---- Connect ----
    connector = MT5Connector()
    if not connector.connect():
        console.print("[red]❌ ບໍ່ສາມາດເຊື່ອມຕໍ່ໄດ້. ກວດສອບ MT5 ຫຼື internet.[/red]")
        sys.exit(1)

    # ---- Run ----
    try:
        if args.loop > 0:
            console.print(f"[cyan]🔄 Auto-refresh ທຸກ {args.loop} ວິນາທີ (Ctrl+C ເພື່ອຢຸດ)[/cyan]")
            while True:
                run_analysis(connector, args.tf, use_ai)
                console.print(f"[dim]⏳ ລໍຖ້າ {args.loop}s...[/dim]")
                time.sleep(args.loop)
        else:
            run_analysis(connector, args.tf, use_ai)

    except KeyboardInterrupt:
        console.print("\n[yellow]👋 ຢຸດໂດຍຜູ້ໃຊ້[/yellow]")
    finally:
        connector.disconnect()


if __name__ == "__main__":
    main()
