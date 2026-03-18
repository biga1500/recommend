"""
Stock data fetcher using yfinance.
Retrieves quotes, fundamentals, and dividend information.
"""

import yfinance as yf
import pandas as pd
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class StockData:
    ticker: str
    company_name: str
    sector: str
    industry: str

    # Quote
    current_price: Optional[float]
    previous_close: Optional[float]
    day_low: Optional[float]
    day_high: Optional[float]
    week_52_low: Optional[float]
    week_52_high: Optional[float]
    volume: Optional[int]
    avg_volume: Optional[int]
    market_cap: Optional[float]

    # Fundamentals
    pe_ratio: Optional[float]
    forward_pe: Optional[float]
    peg_ratio: Optional[float]
    price_to_book: Optional[float]
    price_to_sales: Optional[float]
    ev_to_ebitda: Optional[float]
    eps_ttm: Optional[float]
    eps_forward: Optional[float]
    revenue_growth: Optional[float]
    earnings_growth: Optional[float]
    profit_margin: Optional[float]
    operating_margin: Optional[float]
    roe: Optional[float]
    roa: Optional[float]
    debt_to_equity: Optional[float]
    current_ratio: Optional[float]
    quick_ratio: Optional[float]
    free_cash_flow: Optional[float]
    beta: Optional[float]

    # Dividends
    dividend_yield: Optional[float]
    dividend_rate: Optional[float]
    payout_ratio: Optional[float]
    ex_dividend_date: Optional[str]
    five_year_avg_dividend_yield: Optional[float]
    dividend_history: list = field(default_factory=list)

    # Analyst
    target_mean_price: Optional[float]
    target_low_price: Optional[float]
    target_high_price: Optional[float]
    recommendation: Optional[str]
    number_of_analyst_opinions: Optional[int]


def fetch_stock_data(ticker: str) -> StockData:
    """Fetch comprehensive stock data for a given ticker."""
    stock = yf.Ticker(ticker.upper())
    info = stock.info

    def get(key, default=None):
        val = info.get(key, default)
        return val if val not in (None, "N/A", "", "None") else default

    # Dividend history (last 8 quarters)
    try:
        dividends = stock.dividends
        if not dividends.empty:
            recent = dividends.tail(8)
            div_history = [
                {"date": str(d.date()), "amount": round(float(v), 4)}
                for d, v in recent.items()
            ]
        else:
            div_history = []
    except Exception:
        div_history = []

    return StockData(
        ticker=ticker.upper(),
        company_name=get("longName", get("shortName", ticker)),
        sector=get("sector", "N/A"),
        industry=get("industry", "N/A"),
        # Quote
        current_price=get("currentPrice", get("regularMarketPrice")),
        previous_close=get("previousClose"),
        day_low=get("dayLow"),
        day_high=get("dayHigh"),
        week_52_low=get("fiftyTwoWeekLow"),
        week_52_high=get("fiftyTwoWeekHigh"),
        volume=get("volume"),
        avg_volume=get("averageVolume"),
        market_cap=get("marketCap"),
        # Fundamentals
        pe_ratio=get("trailingPE"),
        forward_pe=get("forwardPE"),
        peg_ratio=get("pegRatio"),
        price_to_book=get("priceToBook"),
        price_to_sales=get("priceToSalesTrailing12Months"),
        ev_to_ebitda=get("enterpriseToEbitda"),
        eps_ttm=get("trailingEps"),
        eps_forward=get("forwardEps"),
        revenue_growth=get("revenueGrowth"),
        earnings_growth=get("earningsGrowth"),
        profit_margin=get("profitMargins"),
        operating_margin=get("operatingMargins"),
        roe=get("returnOnEquity"),
        roa=get("returnOnAssets"),
        debt_to_equity=get("debtToEquity"),
        current_ratio=get("currentRatio"),
        quick_ratio=get("quickRatio"),
        free_cash_flow=get("freeCashflow"),
        beta=get("beta"),
        # Dividends
        dividend_yield=get("dividendYield"),
        dividend_rate=get("dividendRate"),
        payout_ratio=get("payoutRatio"),
        ex_dividend_date=str(pd.to_datetime(get("exDividendDate"), unit="s").date())
        if get("exDividendDate")
        else None,
        five_year_avg_dividend_yield=get("fiveYearAvgDividendYield"),
        dividend_history=div_history,
        # Analyst
        target_mean_price=get("targetMeanPrice"),
        target_low_price=get("targetLowPrice"),
        target_high_price=get("targetHighPrice"),
        recommendation=get("recommendationKey"),
        number_of_analyst_opinions=get("numberOfAnalystOpinions"),
    )


def format_for_prompt(data: StockData) -> str:
    """Format stock data as structured text for the AI prompt."""

    def fmt_pct(v):
        return f"{v*100:.2f}%" if v is not None else "N/A"

    def fmt_float(v, decimals=2):
        return f"{v:.{decimals}f}" if v is not None else "N/A"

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

    div_hist_str = (
        "\n".join(f"  {d['date']}: ${d['amount']}" for d in data.dividend_history)
        if data.dividend_history
        else "  No dividend history available"
    )

    return f"""
=== STOCK ANALYSIS DATA ===
Ticker: {data.ticker}
Company: {data.company_name}
Sector: {data.sector}
Industry: {data.industry}

--- QUOTE ---
Current Price:     ${fmt_float(data.current_price)}
Previous Close:    ${fmt_float(data.previous_close)}
Day Range:         ${fmt_float(data.day_low)} - ${fmt_float(data.day_high)}
52-Week Range:     ${fmt_float(data.week_52_low)} - ${fmt_float(data.week_52_high)}
Volume:            {data.volume:,} (Avg: {data.avg_volume:,})
Market Cap:        {fmt_large(data.market_cap)}
Beta:              {fmt_float(data.beta)}

--- FUNDAMENTALS (VALUATION) ---
P/E Ratio (TTM):   {fmt_float(data.pe_ratio)}
Forward P/E:       {fmt_float(data.forward_pe)}
PEG Ratio:         {fmt_float(data.peg_ratio)}
Price/Book:        {fmt_float(data.price_to_book)}
Price/Sales:       {fmt_float(data.price_to_sales)}
EV/EBITDA:         {fmt_float(data.ev_to_ebitda)}
EPS (TTM):         ${fmt_float(data.eps_ttm)}
EPS (Forward):     ${fmt_float(data.eps_forward)}

--- FUNDAMENTALS (GROWTH & PROFITABILITY) ---
Revenue Growth:    {fmt_pct(data.revenue_growth)}
Earnings Growth:   {fmt_pct(data.earnings_growth)}
Profit Margin:     {fmt_pct(data.profit_margin)}
Operating Margin:  {fmt_pct(data.operating_margin)}
ROE:               {fmt_pct(data.roe)}
ROA:               {fmt_pct(data.roa)}
Free Cash Flow:    {fmt_large(data.free_cash_flow)}

--- FUNDAMENTALS (FINANCIAL HEALTH) ---
Debt/Equity:       {fmt_float(data.debt_to_equity)}
Current Ratio:     {fmt_float(data.current_ratio)}
Quick Ratio:       {fmt_float(data.quick_ratio)}

--- DIVIDENDS ---
Dividend Yield:    {fmt_pct(data.dividend_yield)}
Dividend Rate:     ${fmt_float(data.dividend_rate)} per share/year
Payout Ratio:      {fmt_pct(data.payout_ratio)}
Ex-Dividend Date:  {data.ex_dividend_date or "N/A"}
5-Year Avg Yield:  {fmt_float(data.five_year_avg_dividend_yield)}%

Recent Dividend History:
{div_hist_str}

--- ANALYST CONSENSUS ---
Recommendation:    {(data.recommendation or "N/A").upper()}
Target Price (Avg):{fmt_float(data.target_mean_price)}
Target Price (Low):{fmt_float(data.target_low_price)}
Target Price (High):{fmt_float(data.target_high_price)}
# of Analysts:     {data.number_of_analyst_opinions or "N/A"}
""".strip()
