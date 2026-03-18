"""
Perfis de investidor para o mercado brasileiro.
Cada perfil define objetivos, critérios de análise e sugestões de ativos.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ProfileType(Enum):
    RENDA_MENSAL = "renda_mensal"
    CRESCIMENTO = "crescimento"
    CONSERVADOR = "conservador"


@dataclass
class InvestorProfile:
    tipo: ProfileType
    nome: str
    descricao: str
    objetivo: str
    horizonte: str
    tolerancia_risco: str

    # Critérios prioritários de análise
    criterios_principais: list[str]

    # Ativos sugeridos na B3 para começar
    acoes_sugeridas: list[dict]  # {"ticker": ..., "nome": ..., "motivo": ...}

    # O que o Claude deve priorizar na análise
    foco_analise: str

    # Cor/ícone para display
    cor: str
    icone: str


# ─────────────────────────────────────────────────────────────
# PERFIL 1 — Renda Mensal
# ─────────────────────────────────────────────────────────────
PERFIL_RENDA_MENSAL = InvestorProfile(
    tipo=ProfileType.RENDA_MENSAL,
    nome="Renda Mensal",
    descricao="Quero receber dividendos todo mês para complementar minha renda",
    objetivo="Gerar fluxo de caixa constante e crescente através de proventos",
    horizonte="Longo prazo (5+ anos)",
    tolerancia_risco="Baixo a Moderado",
    criterios_principais=[
        "Dividend Yield acima de 6% ao ano",
        "Payout Ratio sustentável (abaixo de 80%)",
        "Histórico consistente de pagamento de dividendos",
        "Empresas com receita previsível e contratos de longo prazo",
        "Baixo endividamento (Dívida/Patrimônio < 2,0)",
        "Preferência por FIIs e empresas do setor elétrico/saneamento/bancos",
    ],
    acoes_sugeridas=[
        # FIIs — pagam dividendos todo mês
        {"ticker": "MXRF11.SA", "nome": "Maxi Renda FII", "tipo": "FII", "motivo": "FII de recebíveis com pagamento mensal consistente e alto yield"},
        {"ticker": "HGLG11.SA", "nome": "CSHG Logística FII", "tipo": "FII", "motivo": "FII de galpões logísticos com inquilinos de alto padrão e dividendos mensais"},
        {"ticker": "XPML11.SA", "nome": "XP Malls FII", "tipo": "FII", "motivo": "FII de shopping centers com portfólio premium e renda mensal"},
        {"ticker": "KNRI11.SA", "nome": "Kinea Renda Imobiliária", "tipo": "FII", "motivo": "FII híbrido diversificado com pagamento mensal e gestão ativa"},
        {"ticker": "RECR11.SA", "nome": "REC Recebíveis Imobiliários", "tipo": "FII", "motivo": "FII de CRIs com proteção à inflação e renda mensal"},
        # Ações — bons pagadores de dividendos
        {"ticker": "TAEE11.SA", "nome": "Taesa", "tipo": "Ação", "motivo": "Transmissora de energia com contratos regulados e dividend yield entre 8-12%"},
        {"ticker": "EGIE3.SA", "nome": "Engie Brasil", "tipo": "Ação", "motivo": "Geradora de energia com histórico exemplar de dividendos crescentes"},
        {"ticker": "TRPL4.SA", "nome": "ISA CTEEP", "tipo": "Ação", "motivo": "Transmissora com receita garantida por regulação e altos proventos"},
        {"ticker": "BBAS3.SA", "nome": "Banco do Brasil", "tipo": "Ação", "motivo": "Banco com ROE elevado, JCP e dividendos generosos acima de 8%"},
        {"ticker": "CPFE3.SA", "nome": "CPFL Energia", "tipo": "Ação", "motivo": "Distribuidora de energia com fluxo de caixa estável e bons dividendos"},
        {"ticker": "SAPR11.SA", "nome": "Sanepar", "tipo": "Ação", "motivo": "Empresa de saneamento do Paraná com payout alto e receita regulada"},
    ],
    foco_analise=(
        "Para este perfil de RENDA MENSAL, priorize na análise:\n"
        "- Dividend Yield atual vs. histórico (é sustentável?)\n"
        "- Payout Ratio: a empresa está pagando mais do que ganha?\n"
        "- Cobertura dos dividendos pelo Free Cash Flow\n"
        "- Previsibilidade da receita (contratos regulados, receita recorrente)\n"
        "- Histórico de pagamentos nos últimos 5 anos (cortes? crescimento?)\n"
        "- Para FIIs: taxa de vacância, qualidade dos imóveis, duration dos CRIs\n"
        "- Indique se o dividendo cobre a inflação (IPCA) gerando renda real positiva\n"
        "- Recomende COMPRAR apenas se o yield for sustentável e houver margem de segurança no preço"
    ),
    cor="bright_yellow",
    icone="💰",
)

# ─────────────────────────────────────────────────────────────
# PERFIL 2 — Crescimento Rápido
# ─────────────────────────────────────────────────────────────
PERFIL_CRESCIMENTO = InvestorProfile(
    tipo=ProfileType.CRESCIMENTO,
    nome="Crescimento Rápido",
    descricao="Quero multiplicar meu capital no menor tempo possível",
    objetivo="Maximizar a valorização do capital com foco em empresas de alto crescimento",
    horizonte="Médio prazo (1–3 anos)",
    tolerancia_risco="Alto",
    criterios_principais=[
        "Crescimento de receita acima de 15% ao ano",
        "Expansão de margens ao longo do tempo",
        "PEG Ratio abaixo de 1,5 (crescimento a preço justo)",
        "Empresa em mercados com grande potencial (TAM amplo)",
        "Vantagens competitivas claras (moat)",
        "Gestão com histórico de execução e alocação de capital eficiente",
        "Momentum: preço próximo a máximas ou em tendência de alta",
    ],
    acoes_sugeridas=[
        {"ticker": "WEGE3.SA", "nome": "WEG", "tipo": "Ação", "motivo": "Líder global em motores elétricos com crescimento consistente de 20%+ ao ano"},
        {"ticker": "RENT3.SA", "nome": "Localiza", "tipo": "Ação", "motivo": "Líder em locação de veículos com forte expansão e consolidação do setor"},
        {"ticker": "RDVT3.SA", "nome": "Red Ventures", "tipo": "Ação", "motivo": "Empresa de tecnologia/marketing digital com crescimento acelerado"},
        {"ticker": "AGRO3.SA", "nome": "BrasilAgro", "tipo": "Ação", "motivo": "Empresa de terras agrícolas com valorização do portfólio e crescimento de produção"},
        {"ticker": "SMTO3.SA", "nome": "São Martinho", "tipo": "Ação", "motivo": "Sucroenegética com forte expansão em etanol e açúcar, capturando alta dos preços"},
        {"ticker": "VAMO3.SA", "nome": "Vamos Locação", "tipo": "Ação", "motivo": "Locação de caminhões e máquinas com expansão agressiva e alta demanda"},
        {"ticker": "PRIO3.SA", "nome": "PetroRio", "tipo": "Ação", "motivo": "Petrolífera independente com crescimento via aquisições e redução de custo de extração"},
        {"ticker": "RECV3.SA", "nome": "PetroRecôncavo", "tipo": "Ação", "motivo": "Petrolífera de crescimento em campos maduros com baixo custo operacional"},
        {"ticker": "AURE3.SA", "nome": "Auren Energia", "tipo": "Ação", "motivo": "Geradora de energia renovável com forte pipeline de projetos e expansão de capacidade"},
        {"ticker": "INTB3.SA", "nome": "Intelbras", "tipo": "Ação", "motivo": "Fabricante de eletrônicos e segurança com crescimento consistente e margens em expansão"},
    ],
    foco_analise=(
        "Para este perfil de CRESCIMENTO RÁPIDO, priorize na análise:\n"
        "- Taxa de crescimento de receita e lucro nos últimos 3 anos\n"
        "- Expansão ou contração de margens (tendência é mais importante que o nível)\n"
        "- PEG Ratio: o preço pago está justificado pelo crescimento?\n"
        "- Qualidade do balanço: dívida não impede o crescimento?\n"
        "- Posicionamento competitivo: a empresa tem moat ou está em mercado comoditizado?\n"
        "- Upside potencial: compare o preço atual com o preço-alvo dos analistas\n"
        "- Catalisadores de curto prazo: resultados, expansões, contratos relevantes\n"
        "- Avalie o risco de downside: o que pode dar errado?\n"
        "- Recomende COMPRAR apenas se crescimento + valuation justificarem o risco"
    ),
    cor="bright_green",
    icone="🚀",
)

# ─────────────────────────────────────────────────────────────
# PERFIL 3 — Conservador
# ─────────────────────────────────────────────────────────────
PERFIL_CONSERVADOR = InvestorProfile(
    tipo=ProfileType.CONSERVADOR,
    nome="Conservador",
    descricao="Quero preservar meu patrimônio e crescer com segurança",
    objetivo="Proteger o capital investido com crescimento real acima da inflação",
    horizonte="Longo prazo (10+ anos)",
    tolerancia_risco="Baixo",
    criterios_principais=[
        "Empresas líderes de mercado (blue chips)",
        "Beta baixo (abaixo de 1,0): menos volátil que o Ibovespa",
        "Balanço sólido com baixo endividamento",
        "Receita resiliente em crises (setores defensivos)",
        "Histórico longo de geração de valor ao acionista",
        "Governança corporativa forte (Novo Mercado)",
        "Liquidez alta na bolsa",
    ],
    acoes_sugeridas=[
        {"ticker": "ITUB4.SA", "nome": "Itaú Unibanco", "tipo": "Ação", "motivo": "Maior banco privado do Brasil com ROE líder, gestão eficiente e dividendos consistentes"},
        {"ticker": "BBDC4.SA", "nome": "Bradesco", "tipo": "Ação", "motivo": "Banco sólido com diversificação em seguros e histórico de 70+ anos de dividendos"},
        {"ticker": "PETR4.SA", "nome": "Petrobras", "tipo": "Ação", "motivo": "Maior empresa do Brasil com ativos de classe mundial e geração massiva de caixa"},
        {"ticker": "VALE3.SA", "nome": "Vale", "tipo": "Ação", "motivo": "Líder global em minério de ferro com balanço robusto e dividendos expressivos"},
        {"ticker": "WEGE3.SA", "nome": "WEG", "tipo": "Ação", "motivo": "Empresa industrial de excelência com crescimento consistente e quase zero dívida"},
        {"ticker": "ABEV3.SA", "nome": "Ambev", "tipo": "Ação", "motivo": "Líder em bebidas com marcas fortes, fluxo de caixa previsível e baixa dívida"},
        {"ticker": "BBAS3.SA", "nome": "Banco do Brasil", "tipo": "Ação", "motivo": "Banco público com retorno elevado, dividendos altos e exposição ao agronegócio"},
        {"ticker": "EGIE3.SA", "nome": "Engie Brasil", "tipo": "Ação", "motivo": "Melhor empresa de energia do Brasil com receita regulada e governança impecável"},
        {"ticker": "SAPR11.SA", "nome": "Sanepar", "tipo": "Ação", "motivo": "Saneamento básico com concessão de longo prazo e receita praticamente garantida"},
        {"ticker": "TAEE11.SA", "nome": "Taesa", "tipo": "Ação", "motivo": "Transmissão de energia sem risco de volume, contratos de 30 anos e alta previsibilidade"},
    ],
    foco_analise=(
        "Para este perfil CONSERVADOR, priorize na análise:\n"
        "- Solidez do balanço: a empresa sobreviveria a uma crise de 2–3 anos?\n"
        "- Beta e volatilidade: a ação protege contra quedas do mercado?\n"
        "- Posição competitiva: é líder no setor com vantagens difíceis de replicar?\n"
        "- Geração de caixa consistente ao longo dos ciclos econômicos\n"
        "- Valuation: a ação está cara? Calcule margem de segurança\n"
        "- Governança: gestão alinhada com acionistas minoritários?\n"
        "- Proteção contra inflação: a empresa consegue repassar custos?\n"
        "- Compare com a Selic: o retorno esperado (dividendo + valorização) supera o CDI?\n"
        "- Recomende COMPRAR apenas com margem de segurança clara no preço"
    ),
    cor="cyan",
    icone="🛡️",
)

# ─────────────────────────────────────────────────────────────
# Registry
# ─────────────────────────────────────────────────────────────
PROFILES: dict[ProfileType, InvestorProfile] = {
    ProfileType.RENDA_MENSAL: PERFIL_RENDA_MENSAL,
    ProfileType.CRESCIMENTO: PERFIL_CRESCIMENTO,
    ProfileType.CONSERVADOR: PERFIL_CONSERVADOR,
}


def get_profile(tipo: ProfileType) -> InvestorProfile:
    return PROFILES[tipo]


def all_profiles() -> list[InvestorProfile]:
    return list(PROFILES.values())
