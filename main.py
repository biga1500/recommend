#!/usr/bin/env python3
"""
Assessor de Investimentos — Investment Advisor CLI
Analisa ações brasileiras e internacionais com base no perfil do investidor.

Usage:
    python main.py                         # modo interativo (recomendado)
    python main.py TICKER                  # análise sem perfil
    python main.py --perfil renda MXRF11.SA TAEE11.SA
    python main.py --perfil crescimento WEGE3.SA PRIO3.SA
    python main.py --perfil conservador ITUB4.SA VALE3.SA

Perfis disponíveis: renda | crescimento | conservador
"""

import sys
import os
import time
import argparse
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.columns import Columns
from rich import box
from rich.prompt import Prompt, IntPrompt

from stock_data import fetch_stock_data
from advisor import get_recommendation
from profile import (
    ProfileType, InvestorProfile, get_profile, all_profiles,
    PERFIL_RENDA_MENSAL, PERFIL_CRESCIMENTO, PERFIL_CONSERVADOR,
)

console = Console()

PROFILE_ALIAS = {
    "renda": ProfileType.RENDA_MENSAL,
    "renda_mensal": ProfileType.RENDA_MENSAL,
    "crescimento": ProfileType.CRESCIMENTO,
    "growth": ProfileType.CRESCIMENTO,
    "conservador": ProfileType.CONSERVADOR,
    "conservadora": ProfileType.CONSERVADOR,
}


# ─────────────────────────────────────────────────────────────
# Banner & UI helpers
# ─────────────────────────────────────────────────────────────

def print_banner():
    console.print()
    console.print(Panel(
        "[bold white on dark_blue]  ASSESSOR DE INVESTIMENTOS — MERCADO BRASILEIRO  [/]",
        expand=False,
        border_style="blue",
    ))
    console.print("  Powered by [bold cyan]Claude claude-opus-4-6[/] + [bold green]yfinance[/]\n")


def print_profile_card(profile: InvestorProfile):
    """Display a rich summary card for a profile."""
    table = Table(box=box.ROUNDED, border_style=profile.cor, show_header=False, expand=False)
    table.add_column("", style="dim", width=24)
    table.add_column("", width=52)

    table.add_row("Perfil", f"[bold {profile.cor}]{profile.icone}  {profile.nome}[/]")
    table.add_row("Objetivo", profile.objetivo)
    table.add_row("Horizonte", profile.horizonte)
    table.add_row("Risco", profile.tolerancia_risco)
    table.add_row("Descrição", f"[italic]{profile.descricao}[/]")

    console.print(table)


def print_profile_selection_menu() -> InvestorProfile:
    """Interactive profile selection menu. Returns chosen profile."""
    console.print()
    console.rule("[bold blue]Selecione seu Perfil de Investidor")
    console.print()

    profiles = all_profiles()
    for i, p in enumerate(profiles, 1):
        console.print(
            Panel(
                f"[bold {p.cor}]{p.icone}  {p.nome}[/]\n"
                f"[white]{p.descricao}[/]\n"
                f"[dim]Horizonte: {p.horizonte}  |  Risco: {p.tolerancia_risco}[/]",
                title=f"[dim]Opção {i}[/]",
                border_style=p.cor,
                expand=False,
                width=70,
            )
        )
        console.print()

    while True:
        choice = IntPrompt.ask(
            "[bold]Digite o número do perfil[/] (1, 2 ou 3)",
            default=1,
        )
        if 1 <= choice <= len(profiles):
            chosen = profiles[choice - 1]
            console.print(
                f"\n[bold green]✓ Perfil selecionado:[/] {chosen.icone} [bold {chosen.cor}]{chosen.nome}[/]\n"
            )
            return chosen
        console.print("[red]Opção inválida. Escolha 1, 2 ou 3.[/]")


def print_suggested_tickers(profile: InvestorProfile):
    """Show suggested tickers for the profile with a prompt to use them."""
    console.print()
    console.rule(f"[bold {profile.cor}]{profile.icone} Ativos Sugeridos para o Perfil {profile.nome}")
    console.print()

    # Split into FIIs and Ações
    fiis = [a for a in profile.acoes_sugeridas if a.get("tipo") == "FII"]
    acoes = [a for a in profile.acoes_sugeridas if a.get("tipo") != "FII"]

    def make_table(title: str, items: list[dict], border: str) -> Table:
        t = Table(
            title=f"[bold]{title}[/]",
            box=box.SIMPLE_HEAVY,
            border_style=border,
            show_lines=True,
        )
        t.add_column("Ticker", style=f"bold {border}", width=14)
        t.add_column("Nome", width=22)
        t.add_column("Por que faz sentido?", width=48)
        for item in items:
            t.add_row(item["ticker"].replace(".SA", ""), item["nome"], item["motivo"])
        return t

    if fiis and acoes:
        console.print(make_table("FIIs", fiis, "yellow"))
        console.print()
        console.print(make_table("Ações", acoes, profile.cor))
    elif fiis:
        console.print(make_table("FIIs", fiis, "yellow"))
    else:
        console.print(make_table("Ações", acoes, profile.cor))

    console.print()


def ask_tickers_to_analyze(profile: InvestorProfile) -> list[str]:
    """Ask which tickers to analyze, with suggested defaults."""
    suggested = [a["ticker"] for a in profile.acoes_sugeridas[:4]]
    suggested_str = " ".join(t.replace(".SA", "") for t in suggested)

    console.print(
        f"[dim]Sugestão:[/] [cyan]{suggested_str}[/]  [dim](pressione Enter para usar)[/]"
    )
    raw = Prompt.ask(
        "[bold]Tickers para analisar[/] (separados por espaço, sufixo .SA automático para B3)",
        default=suggested_str,
    )

    tickers = []
    for t in raw.upper().split():
        # Auto-append .SA for B3 tickers that don't have it and look Brazilian
        # (ends with digit or common Brazilian suffixes)
        if not t.endswith(".SA") and not "." in t and (t[-1].isdigit() or t.endswith(("3", "4", "11"))):
            t = t + ".SA"
        tickers.append(t)
    return tickers


# ─────────────────────────────────────────────────────────────
# Data display
# ─────────────────────────────────────────────────────────────

def print_stock_summary_table(stock, profile: InvestorProfile = None):
    """Print a quick-glance data table before the AI analysis."""
    border = profile.cor if profile else "cyan"

    table = Table(
        title=f"[bold]{stock.ticker}[/] — {stock.company_name}",
        box=box.ROUNDED,
        border_style=border,
        show_header=True,
        header_style=f"bold {border}",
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

    row("Setor", stock.sector or "N/A", "yellow")
    row("Preço Atual", fmt(stock.current_price, "$"), "bright_green")
    row("Fechamento Anterior", fmt(stock.previous_close, "$"))
    row("Mín / Máx (dia)", f"${fmt(stock.day_low)} / ${fmt(stock.day_high)}")
    row("Mín / Máx (52 semanas)", f"${fmt(stock.week_52_low)} / ${fmt(stock.week_52_high)}")
    row("Market Cap", fmt_large(stock.market_cap), "cyan")
    row("Beta", fmt(stock.beta))

    table.add_section()

    row("P/L (TTM)", fmt(stock.pe_ratio))
    row("P/L Futuro", fmt(stock.forward_pe))
    row("PEG Ratio", fmt(stock.peg_ratio))
    row("P/VP", fmt(stock.price_to_book))
    row("EV/EBITDA", fmt(stock.ev_to_ebitda))
    row("EPS (TTM)", fmt(stock.eps_ttm, "$"))

    table.add_section()

    row("Margem de Lucro", fmt_pct(stock.profit_margin), "green")
    row("ROE", fmt_pct(stock.roe), "green")
    row("ROA", fmt_pct(stock.roa))
    row("Cresc. Receita (YoY)", fmt_pct(stock.revenue_growth))
    row("Cresc. Lucro (YoY)", fmt_pct(stock.earnings_growth))

    table.add_section()

    row("Dívida / Patrimônio",
        fmt(stock.debt_to_equity),
        "red" if (stock.debt_to_equity or 0) > 2 else "white")
    row("Liquidez Corrente", fmt(stock.current_ratio))
    row("Free Cash Flow", fmt_large(stock.free_cash_flow), "green")

    table.add_section()

    dy_color = "bright_yellow" if (stock.dividend_yield or 0) > 0.05 else "white"
    row("Dividend Yield", fmt_pct(stock.dividend_yield), dy_color)
    row("Dividendo Anual / Ação", fmt(stock.dividend_rate, "$"))
    row("Payout Ratio", fmt_pct(stock.payout_ratio))
    row("Yield Médio 5 anos", fmt(stock.five_year_avg_dividend_yield, suffix="%"))

    table.add_section()

    rec = (stock.recommendation or "N/A").upper()
    rec_color = {
        "BUY": "bright_green", "STRONG_BUY": "green",
        "HOLD": "yellow", "SELL": "red", "STRONG_SELL": "bright_red",
    }.get(rec, "white")
    row("Recomendação Analistas", rec, rec_color)
    row("Preço-Alvo (Médio)", fmt(stock.target_mean_price, "$"))
    row("Preço-Alvo (Min / Max)", f"${fmt(stock.target_low_price)} / ${fmt(stock.target_high_price)}")
    row("Nº de Analistas", str(stock.number_of_analyst_opinions or "N/A"))

    console.print(table)
    console.print()


# ─────────────────────────────────────────────────────────────
# Core analysis flow
# ─────────────────────────────────────────────────────────────

def analyze_ticker(ticker: str, profile: InvestorProfile = None):
    label = f"{ticker.upper()}"
    if profile:
        label += f"  [{profile.icone} {profile.nome}]"
    console.rule(f"[bold blue]Analisando: {label}")
    console.print()

    with console.status(f"[cyan]Buscando dados de mercado para [bold]{ticker}[/]...", spinner="dots"):
        try:
            stock = fetch_stock_data(ticker)
        except Exception as e:
            console.print(f"[red]Erro ao buscar dados de {ticker}: {e}[/]")
            return

    if stock.current_price is None:
        console.print(f"[red]Ticker '{ticker}' não encontrado ou sem dados disponíveis.[/]")
        console.print("[dim]Dica: Para ações da B3, use o sufixo .SA (ex: PETR4.SA, MXRF11.SA)[/]")
        return

    print_stock_summary_table(stock, profile)

    profile_label = f"{profile.icone} {profile.nome}" if profile else "Geral"
    console.print(Panel(
        f"[bold cyan]Gerando análise com Claude claude-opus-4-6...[/]\n"
        f"[dim]Perfil: {profile_label}[/]",
        border_style="cyan",
        expand=False,
    ))
    console.print()

    try:
        _, _ = get_recommendation(ticker, profile)
    except Exception as e:
        console.print(f"[red]Erro ao gerar recomendação: {e}[/]")
        return

    console.print()
    console.rule(f"[dim]Análise de {ticker.upper()} concluída")
    console.print()


# ─────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────

def parse_args():
    parser = argparse.ArgumentParser(
        description="Assessor de Investimentos — B3 & Mercado Internacional",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "tickers",
        nargs="*",
        help="Tickers para analisar (ex: PETR4.SA WEGE3.SA AAPL)",
    )
    parser.add_argument(
        "--perfil", "-p",
        choices=list(PROFILE_ALIAS.keys()),
        metavar="PERFIL",
        help="Perfil do investidor: renda | crescimento | conservador",
    )
    return parser.parse_args()


def main():
    print_banner()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        console.print(
            "[bold red]ERRO:[/] Variável [bold]ANTHROPIC_API_KEY[/] não definida.\n"
            "Configure antes de executar:\n"
            "  [dim]export ANTHROPIC_API_KEY=sua_chave_aqui[/]"
        )
        sys.exit(1)

    args = parse_args()

    # Resolve profile from flag if provided
    profile: InvestorProfile | None = None
    if args.perfil:
        profile = get_profile(PROFILE_ALIAS[args.perfil])
        print_profile_card(profile)
        console.print()

    # Interactive mode when no args given
    if not args.tickers and not args.perfil:
        profile = print_profile_selection_menu()
        print_profile_card(profile)
        print_suggested_tickers(profile)
        tickers = ask_tickers_to_analyze(profile)
    elif not args.tickers:
        # Profile given but no tickers — show suggestions and ask
        print_suggested_tickers(profile)
        tickers = ask_tickers_to_analyze(profile)
    else:
        tickers = [t.upper() for t in args.tickers]

    if not tickers:
        console.print("[red]Nenhum ticker informado. Encerrando.[/]")
        sys.exit(1)

    # Run analysis for each ticker
    for i, ticker in enumerate(tickers):
        if i > 0:
            console.print()
            time.sleep(1)
        analyze_ticker(ticker, profile)

    console.print(Panel(
        "[bold green]Análise concluída![/]\n"
        "[dim]Esta análise é informativa. Consulte um assessor financeiro habilitado antes de investir.[/]",
        border_style="green",
        expand=False,
    ))


if __name__ == "__main__":
    main()
