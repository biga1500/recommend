#!/usr/bin/env python3
"""
Assessor de Investimentos — Investment Advisor CLI
Analisa ações com cotações, fundamentos e dividendos via Claude claude-opus-4-6.

Usage:
    python main.py TICKER [TICKER2 ...]

Examples:
    python main.py AAPL
    python main.py PETR4.SA VALE3.SA ITUB4.SA
    python main.py MSFT GOOGL NVDA
"""

import sys
import os
import time
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from stock_data import fetch_stock_data
from advisor import get_recommendation

console = Console()


def print_banner():
    banner = Text()
    banner.append("  ASSESSOR DE INVESTIMENTOS  ", style="bold white on dark_blue")
    console.print()
    console.print(Panel(banner, expand=False, border_style="blue"))
    console.print(
        "  Powered by [bold cyan]Claude claude-opus-4-6[/] + [bold green]yfinance[/]\n"
    )


def print_stock_summary_table(stock):
    """Print a quick-glance data table before the AI analysis."""
    table = Table(
        title=f"[bold]{stock.ticker}[/] — {stock.company_name}",
        box=box.ROUNDED,
        border_style="cyan",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Indicador", style="dim", width=28)
    table.add_column("Valor", justify="right", width=22)

    def row(label, value, color="white"):
        table.add_row(label, f"[{color}]{value}[/{color}]")

    def fmt(v, prefix="", decimals=2, suffix=""):
        if v is None:
            return "N/A"
        return f"{prefix}{v:.{decimals}f}{suffix}"

    def fmt_large(v):
        if v is None:
            return "N/A"
        if abs(v) >= 1e12:
            return f"${v/1e12:.2f}T"
        if abs(v) >= 1e9:
            return f"${v/1e9:.2f}B"
        if abs(v) >= 1e6:
            return f"${v/1e6:.2f}M"
        return f"${v:,.0f}"

    def fmt_pct(v):
        if v is None:
            return "N/A"
        return f"{v*100:.2f}%"

    # Price section
    row("Setor", stock.sector or "N/A", "yellow")
    row("Preço Atual", fmt(stock.current_price, "$"), "bright_green")
    row("Fechamento Anterior", fmt(stock.previous_close, "$"))
    row("Mínima / Máxima (dia)", f"${fmt(stock.day_low)} / ${fmt(stock.day_high)}")
    row("Mínima / Máxima (52s)", f"${fmt(stock.week_52_low)} / ${fmt(stock.week_52_high)}")
    row("Market Cap", fmt_large(stock.market_cap), "cyan")
    row("Beta", fmt(stock.beta))

    table.add_section()

    # Valuation
    row("P/L (TTM)", fmt(stock.pe_ratio), "white")
    row("P/L Futuro", fmt(stock.forward_pe))
    row("PEG Ratio", fmt(stock.peg_ratio))
    row("P/VP", fmt(stock.price_to_book))
    row("EV/EBITDA", fmt(stock.ev_to_ebitda))
    row("EPS (TTM)", fmt(stock.eps_ttm, "$"))
    row("EPS Futuro", fmt(stock.eps_forward, "$"))

    table.add_section()

    # Profitability
    row("Margem de Lucro", fmt_pct(stock.profit_margin), "green")
    row("Margem Operacional", fmt_pct(stock.operating_margin))
    row("ROE", fmt_pct(stock.roe), "green")
    row("ROA", fmt_pct(stock.roa))
    row("Crescimento Receita", fmt_pct(stock.revenue_growth))
    row("Crescimento Lucro", fmt_pct(stock.earnings_growth))

    table.add_section()

    # Financial health
    row("Dívida/Patrimônio", fmt(stock.debt_to_equity), "red" if (stock.debt_to_equity or 0) > 2 else "white")
    row("Liquidez Corrente", fmt(stock.current_ratio))
    row("Liquidez Seca", fmt(stock.quick_ratio))
    row("Free Cash Flow", fmt_large(stock.free_cash_flow), "green")

    table.add_section()

    # Dividends
    row("Dividend Yield", fmt_pct(stock.dividend_yield), "bright_yellow")
    row("Dividendo Anual/Ação", fmt(stock.dividend_rate, "$"))
    row("Payout Ratio", fmt_pct(stock.payout_ratio))
    row("Yield Médio 5 anos", fmt(stock.five_year_avg_dividend_yield, suffix="%"))

    table.add_section()

    # Analyst
    rec = (stock.recommendation or "N/A").upper()
    rec_color = {
        "BUY": "bright_green",
        "STRONG_BUY": "green",
        "HOLD": "yellow",
        "SELL": "red",
        "STRONG_SELL": "bright_red",
    }.get(rec, "white")
    row("Recomendação Analistas", rec, rec_color)
    row("Preço-Alvo Médio", fmt(stock.target_mean_price, "$"))
    row("Preço-Alvo (Min/Max)", f"${fmt(stock.target_low_price)} / ${fmt(stock.target_high_price)}")
    row("Nº de Analistas", str(stock.number_of_analyst_opinions or "N/A"))

    console.print(table)
    console.print()


def analyze_ticker(ticker: str):
    console.rule(f"[bold blue]Analisando: {ticker.upper()}")
    console.print()

    # Step 1: Fetch data
    with console.status(f"[cyan]Buscando dados de mercado para [bold]{ticker}[/]...", spinner="dots"):
        try:
            stock = fetch_stock_data(ticker)
        except Exception as e:
            console.print(f"[red]Erro ao buscar dados de {ticker}: {e}[/]")
            return

    if stock.current_price is None:
        console.print(f"[red]Ticker '{ticker}' não encontrado ou sem dados disponíveis.[/]")
        return

    # Step 2: Show data table
    print_stock_summary_table(stock)

    # Step 3: AI recommendation (streams directly to console)
    console.print(Panel(
        "[bold cyan]Gerando análise com Claude claude-opus-4-6...[/]",
        border_style="cyan",
        expand=False,
    ))
    console.print()

    try:
        _, recommendation = get_recommendation(ticker)
    except Exception as e:
        console.print(f"[red]Erro ao gerar recomendação: {e}[/]")
        return

    console.print()
    console.rule(f"[dim]Análise de {ticker.upper()} concluída")
    console.print()


def main():
    print_banner()

    if len(sys.argv) < 2:
        # Interactive mode
        console.print("[yellow]Nenhum ticker fornecido. Modo interativo.[/]\n")
        console.print("Digite um ou mais tickers separados por espaço (ex: AAPL MSFT PETR4.SA):")
        user_input = input(">>> ").strip()
        tickers = user_input.upper().split()
        if not tickers:
            console.print("[red]Nenhum ticker informado. Encerrando.[/]")
            sys.exit(1)
    else:
        tickers = [t.upper() for t in sys.argv[1:]]

    # Validate API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        console.print(
            "[bold red]ERRO:[/] Variável de ambiente [bold]ANTHROPIC_API_KEY[/] não definida.\n"
            "Configure-a antes de executar:\n"
            "  [dim]export ANTHROPIC_API_KEY=sua_chave_aqui[/]"
        )
        sys.exit(1)

    for i, ticker in enumerate(tickers):
        if i > 0:
            console.print()
            time.sleep(1)  # brief pause between tickers
        analyze_ticker(ticker)

    console.print(
        Panel(
            "[bold green]Análise concluída![/]\n"
            "[dim]Lembre-se: esta análise é informativa. Consulte um assessor financeiro habilitado antes de investir.[/]",
            border_style="green",
            expand=False,
        )
    )


if __name__ == "__main__":
    main()
