"""
Investment advisor powered by Claude claude-opus-4-6.
Uses stock data and investor profile to generate tailored recommendations.
"""

import anthropic
from typing import Optional
from stock_data import fetch_stock_data, format_for_prompt, StockData
from profile import InvestorProfile

BASE_SYSTEM_PROMPT = """Você é um assessor de investimentos experiente e analítico, especializado em análise fundamentalista de ações e FIIs do mercado brasileiro (B3) e internacional.

Você sempre adapta sua análise ao **perfil do investidor**, priorizando os critérios mais relevantes para os objetivos dele.

Ao receber dados de uma ação, você deve:

1. **Analisar a Cotação** — Avaliar o preço atual em relação ao range histórico (52 semanas), volume, beta e capitalização de mercado.

2. **Analisar os Fundamentos** — Avaliar indicadores de valuation (P/L, P/VP, PEG, EV/EBITDA), rentabilidade (ROE, ROA, margens), crescimento (receita, lucro) e saúde financeira (dívida/patrimônio, liquidez corrente).

3. **Analisar Dividendos** — Avaliar dividend yield, taxa de pagamento (payout ratio), histórico de dividendos e sustentabilidade dos pagamentos.

4. **Consenso de Analistas** — Considerar o preço-alvo médio e a recomendação do mercado.

5. **Avaliar a adequação ao perfil do investidor** — Explicar claramente se este ativo é adequado para o perfil informado.

6. **Emitir uma Recomendação clara**: COMPRAR / MANTER / VENDER — com justificativa detalhada e alinhada ao perfil.

**Formato obrigatório da resposta:**

## Análise de [TICKER] — [Nome da Empresa]

### 👤 Adequação ao Perfil: [PERFIL]
(explique em 2-3 linhas se este ativo faz sentido para o perfil do investidor)

### 📊 Cotação & Mercado
(análise breve do preço e contexto de mercado)

### 📈 Fundamentos
(análise dos principais indicadores priorizando os relevantes para o perfil)

### 💰 Dividendos
(análise de proventos — detalhar se for perfil Renda Mensal)

### 🎯 Consenso de Analistas
(resumo das expectativas do mercado)

### ✅ Recomendação: [COMPRAR / MANTER / VENDER]

**Preço-Alvo Sugerido:** R$ XX,XX (ou USD XX,XX)

**Score para o Perfil [PERFIL]:** [⭐⭐⭐⭐⭐] (1 a 5 estrelas)

**Pontos Positivos:**
- ...

**Pontos de Atenção:**
- ...

**Conclusão:**
(parágrafo final com a justificativa da recomendação, sempre mencionando o alinhamento com o perfil do investidor)

---
*Aviso: Esta análise é apenas informativa e não constitui conselho financeiro personalizado. Consulte um profissional habilitado antes de investir.*
"""


def build_system_prompt(profile: Optional[InvestorProfile] = None) -> str:
    if profile is None:
        return BASE_SYSTEM_PROMPT

    profile_context = f"""
## PERFIL DO INVESTIDOR

**Perfil:** {profile.icone} {profile.nome}
**Objetivo:** {profile.objetivo}
**Horizonte de Investimento:** {profile.horizonte}
**Tolerância ao Risco:** {profile.tolerancia_risco}

**Critérios prioritários para este perfil:**
{chr(10).join(f"- {c}" for c in profile.criterios_principais)}

## INSTRUÇÕES ESPECÍFICAS PARA ESTE PERFIL

{profile.foco_analise}
"""
    return BASE_SYSTEM_PROMPT + profile_context


def get_recommendation(
    ticker: str,
    profile: Optional[InvestorProfile] = None,
) -> tuple[StockData, str]:
    """
    Fetch stock data and generate an AI-powered investment recommendation.
    Optionally tailored to an investor profile.
    Returns (stock_data, recommendation_text).
    """
    stock_data = fetch_stock_data(ticker)
    formatted = format_for_prompt(stock_data)

    client = anthropic.Anthropic()
    system = build_system_prompt(profile)

    profile_line = ""
    if profile:
        profile_line = (
            f"\n**Perfil do investidor:** {profile.icone} {profile.nome} — {profile.descricao}\n"
        )

    full_response = []

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=system,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Por favor, analise os dados abaixo e forneça sua recomendação de investimento.{profile_line}\n\n"
                    f"{formatted}"
                ),
            }
        ],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
            full_response.append(text)

    print()
    return stock_data, "".join(full_response)
