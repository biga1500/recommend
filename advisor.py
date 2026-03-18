"""
Investment advisor powered by Claude claude-opus-4-6.
Uses stock data to generate buy/hold/sell recommendations.
"""

import anthropic
from stock_data import fetch_stock_data, format_for_prompt, StockData

SYSTEM_PROMPT = """Você é um assessor de investimentos experiente e analítico, especializado em análise fundamentalista de ações.

Ao receber dados de uma ação, você deve:

1. **Analisar a Cotação** — Avaliar o preço atual em relação ao range histórico (52 semanas), volume, beta e capitalização de mercado.

2. **Analisar os Fundamentos** — Avaliar indicadores de valuation (P/L, P/VP, PEG, EV/EBITDA), rentabilidade (ROE, ROA, margens), crescimento (receita, lucro) e saúde financeira (dívida/patrimônio, liquidez corrente).

3. **Analisar Dividendos** — Avaliar dividend yield, taxa de pagamento (payout ratio), histórico de dividendos e sustentabilidade dos pagamentos.

4. **Consenso de Analistas** — Considerar o preço-alvo médio e a recomendação do mercado.

5. **Emitir uma Recomendação clara**: COMPRAR / MANTER / VENDER — com justificativa detalhada.

**Formato da resposta:**

## Análise de [TICKER] — [Nome da Empresa]

### 📊 Cotação & Mercado
(análise breve)

### 📈 Fundamentos
(análise dos principais indicadores)

### 💰 Dividendos
(análise de proventos)

### 🎯 Consenso de Analistas
(resumo das expectativas do mercado)

### ✅ Recomendação: [COMPRAR / MANTER / VENDER]

**Preço-Alvo Sugerido:** R$ XX,XX (ou USD XX,XX)

**Pontos Positivos:**
- ...

**Pontos de Atenção:**
- ...

**Conclusão:**
(parágrafo final com a justificativa da recomendação)

---
*Aviso: Esta análise é apenas informativa e não constitui conselho financeiro personalizado. Consulte um profissional habilitado antes de investir.*
"""


def get_recommendation(ticker: str) -> tuple[StockData, str]:
    """
    Fetch stock data and generate an AI-powered investment recommendation.
    Returns (stock_data, recommendation_text).
    """
    stock_data = fetch_stock_data(ticker)
    formatted = format_for_prompt(stock_data)

    client = anthropic.Anthropic()

    full_response = []

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Por favor, analise os dados abaixo e forneça sua recomendação de investimento:\n\n"
                    f"{formatted}"
                ),
            }
        ],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
            full_response.append(text)

    print()  # newline after streaming
    return stock_data, "".join(full_response)
