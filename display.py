# ==========================================
# display.py - Rich Terminal UI
# ==========================================

from rich.console import Console
from rich.table   import Table
from rich.panel   import Panel
from rich.text    import Text
from rich         import box
from rich.rule    import Rule
from datetime     import datetime
from config       import TIMEFRAME_LABELS

console = Console()


def _signal_style(signal: str) -> tuple[str, str]:
    """Return (color, emoji) for a signal string"""
    s = signal.upper()
    if "BUY"     in s or "BULLISH" in s: return "bright_green", "🟢"
    if "SELL"    in s or "BEARISH" in s: return "bright_red",   "🔴"
    return "yellow", "🟡"


def print_header():
    console.print()
    console.print(Panel(
        Text("⚡ XAUUSD GOLD — AI Trading Analyzer ⚡\nPowered by Claude AI + MT5",
             justify="center", style="bold white"),
        style="bold yellow",
        box=box.DOUBLE_EDGE,
    ))
    console.print(f"[dim]ເວລາ: {datetime.now().strftime('%Y-%m-%d  %H:%M:%S')}[/dim]")
    console.print()


def print_price(price: float):
    console.print(Panel(
        f"[bold yellow]💰  ລາຄາປັດຈຸບັນ:  ${price:,.2f}  USD[/bold yellow]",
        box=box.SIMPLE_HEAVY,
    ))
    console.print()


def print_indicators(tf: str, data: dict):
    label = TIMEFRAME_LABELS.get(tf, tf)
    console.print(Rule(f"[bold cyan]📊 {label}[/bold cyan]", style="cyan"))

    table = Table(box=box.SIMPLE_HEAD, show_header=True,
                  header_style="bold magenta", min_width=60)
    table.add_column("Indicator",  style="bold", width=20)
    table.add_column("ຄ່າ",        width=22)
    table.add_column("ສັນຍານ",      width=18)

    # RSI
    rsi   = data["rsi_value"]
    r_col = "bright_red" if rsi > 70 else "bright_green" if rsi < 30 else "white"
    r_sig = "🔴 Overbought" if rsi > 70 else "🟢 Oversold" if rsi < 30 else \
            "🟢 Bullish" if rsi > 55 else "🔴 Bearish" if rsi < 45 else "🟡 Neutral"
    table.add_row("RSI (14)", f"[{r_col}]{rsi:.2f}[/{r_col}]", r_sig)

    # MACD
    m = data["macd"]
    table.add_row(
        "MACD",
        f"H={m['histogram']:+.4f}",
        m["crossover_text"]
    )

    # MA
    ma = data["ma"]
    ma_bias = "🟢 Bullish" if ma["above_ema50"] and ma["above_ema200"] else \
              "🔴 Bearish" if not ma["above_ema50"] and not ma["above_ema200"] else "🟡 Mixed"
    table.add_row(
        "EMA 20/50/200",
        f"{ma['ema20']:.1f} / {ma['ema50']:.1f} / {ma['ema200']:.1f}",
        ma_bias
    )
    table.add_row(
        "EMA Cross",
        f"20/50 {ma['ema20_50'].split()[1]}",
        ma["ema50_200"]
    )

    # BB
    bb = data["bb"]
    bb_col = "bright_red" if "Overbought" in bb["position"] else \
             "bright_green" if "Oversold" in bb["position"] else "white"
    table.add_row(
        "Bollinger Bands",
        f"[{bb_col}]W={bb['width_pct']:.1f}%  %B={bb['pct_b']:.0f}%[/{bb_col}]",
        bb["position"][:25]
    )

    # S/R
    support, resistance = data["sr"]
    if resistance:
        table.add_row("Resistance", " | ".join([f"${r:.1f}" for r in resistance[:2]]), "—")
    if support:
        table.add_row("Support",    " | ".join([f"${s:.1f}" for s in support[:2]]),    "—")

    console.print(table)
    console.print()


def print_tf_scores(scores: dict):
    console.print(Rule("[bold white]📈 Timeframe Score Summary[/bold white]"))
    table = Table(box=box.SIMPLE_HEAD, show_header=True,
                  header_style="bold white", min_width=50)
    table.add_column("Timeframe",  width=18)
    table.add_column("Score",      width=8)
    table.add_column("Bias",       width=24)

    for tf, score in scores.items():
        if score is None:
            continue
        bar_len = abs(score) // 5
        if score > 20:
            bar = "▓" * bar_len
            color = "bright_green"
            bias = f"🟢 BULLISH ({score:+d})"
        elif score < -20:
            bar = "▓" * bar_len
            color = "bright_red"
            bias = f"🔴 BEARISH ({score:+d})"
        else:
            bar = "░" * max(1, bar_len)
            color = "yellow"
            bias = f"🟡 NEUTRAL ({score:+d})"

        table.add_row(TIMEFRAME_LABELS.get(tf, tf), f"[{color}]{score:+d}[/{color}]", bias)

    console.print(table)
    console.print()


def print_ai_result(result: dict, current_price: float):
    if not result:
        console.print("[red]❌ ບໍ່ໄດ້ຮັບຜົນຈາກ AI[/red]")
        return

    signal = result.get("signal", "HOLD")
    conf   = result.get("confidence", 0)
    color, emoji = _signal_style(signal)

    # ---- Main Signal Panel ----
    signal_text = Text()
    signal_text.append(f"\n  {emoji}  SIGNAL:  ", style="bold white")
    signal_text.append(f"{signal}  ", style=f"bold {color}")
    signal_text.append(f"  (Confidence: {conf}%)\n", style="bold white")

    panel_style = "bright_green" if "BUY" in signal else \
                  "bright_red"   if "SELL" in signal else "yellow"

    console.print(Panel(signal_text, title="[bold]🤖 AI Trading Signal[/bold]",
                        style=panel_style, box=box.HEAVY))
    console.print()

    # ---- Levels Table ----
    table = Table(title="💡 ລາຄາແນະນຳ", box=box.ROUNDED,
                  header_style="bold cyan", min_width=55)
    table.add_column("ລາຍການ",     style="bold",          width=20)
    table.add_column("ລາຄາ (USD)", justify="right",       width=14)
    table.add_column("ຫ່າງ %",     justify="right",       width=10)

    def pct(price):
        return f"{(price - current_price) / current_price * 100:+.2f}%"

    # Entry zone
    ez = result.get("entry_zone", {})
    if ez:
        ez_str = f"${ez.get('min', 0):,.2f} – ${ez.get('max', 0):,.2f}"
        table.add_row("📍 Entry Zone", ez_str, "—")
    elif result.get("entry_price"):
        table.add_row("📍 Entry", f"${result['entry_price']:,.2f}", pct(result["entry_price"]))

    # Stop Loss
    sl = result.get("stop_loss")
    if sl:
        table.add_row("🛑 Stop Loss", f"[red]${sl:,.2f}[/red]", f"[red]{pct(sl)}[/red]")

    # Take Profits
    for i, key in enumerate(["take_profit_1", "take_profit_2", "take_profit_3"], 1):
        tp = result.get(key)
        if tp:
            table.add_row(f"🎯 Take Profit {i}", f"[green]${tp:,.2f}[/green]",
                          f"[green]{pct(tp)}[/green]")

    rr = result.get("risk_reward_ratio")
    if rr:
        table.add_row("⚖️ Risk/Reward", f"1 : {rr:.2f}", "—")

    console.print(table)
    console.print()

    # ---- Timeframe Bias ----
    tf_bias = result.get("timeframe_bias", {})
    if tf_bias:
        console.print(Rule("[bold]Timeframe Bias[/bold]"))
        row_parts = []
        for tf, bias in tf_bias.items():
            c, e = _signal_style(bias)
            row_parts.append(f"  [{c}]{tf}: {e} {bias}[/{c}]")
        console.print("  ".join(row_parts))
        console.print()

    # ---- Key Levels ----
    kl = result.get("key_levels", {})
    if kl:
        res_lvls = kl.get("strong_resistance", [])
        sup_lvls = kl.get("strong_support", [])
        if res_lvls:
            r_str = "  |  ".join([f"[red]${r:,.2f}[/red]" for r in res_lvls[:4]])
            console.print(f"[bold]🔺 Strong Resistance:[/bold]  {r_str}")
        if sup_lvls:
            s_str = "  |  ".join([f"[green]${s:,.2f}[/green]" for s in sup_lvls[:4]])
            console.print(f"[bold]🔻 Strong Support:[/bold]    {s_str}")
        console.print()

    # ---- Reasoning ----
    reasoning = result.get("reasoning", "")
    if reasoning:
        console.print(Panel(reasoning, title="[bold]📝 AI Reasoning[/bold]",
                            style="dim", box=box.ROUNDED))
        console.print()

    # ---- Risks ----
    risks = result.get("risks", "")
    if risks:
        console.print(Panel(f"⚠️  {risks}", title="[bold red]ຄວາມສ່ຽງ[/bold red]",
                            style="red", box=box.ROUNDED))
        console.print()

    # ---- Best Timeframe ----
    best = result.get("best_timeframe", "")
    if best:
        console.print(f"[bold]⏰ Timeframe ດີທີ່ສຸດ:[/bold]  [bright_cyan]{best}[/bright_cyan]")
        console.print()


def print_footer():
    console.print(Rule(style="dim"))
    console.print("[dim]⚠️  ຄຳເຕືອນ: ຂໍ້ມູນນີ້ແມ່ນເພື່ອການສຶກສາເທົ່ານັ້ນ. "
                  "ການ trade ມີຄວາມສ່ຽງ. ກວດສອບຂໍ້ມູນກ່ອນຕັດສິນໃຈ.[/dim]")
    console.print()
