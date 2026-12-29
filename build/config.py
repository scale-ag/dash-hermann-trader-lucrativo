# -*- coding: utf-8 -*-
"""
Configuração do cliente — TEMPLATE.

Este é o ÚNICO arquivo que precisa ser editado para colocar o funil de um
cliente novo no ar. Já preenchido para Hermann Greb — Desafio Trader Lucrativo (o build
se recusa a rodar enquanto algum marcador de texto continuar aqui).
Ordem completa: "CHECKLIST DE NOVO CLIENTE" no topo do CLAUDE.md.

Depois de editar, teste localmente:

    python build/build.py --meta-file meta.csv --sales-file sales.csv --out dist/index.html

`build/config.example.py` é a cópia intacta deste modelo — mantenha-o
sem preencher, para restaurar o config.py se precisar começar do zero.
"""
from __future__ import annotations

# ==========================================================================
# 1) PLANILHA(S) DO CLIENTE (Google Sheets)
# ==========================================================================
# SPREADSHEET_ID: o trecho entre /d/ e /edit na URL da planilha
#   (https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit#gid=...)
# GID_META / GID_SALES: o número depois de "gid=" na URL de cada aba.
# A planilha precisa estar com o link público em modo "Qualquer pessoa com
# o link pode visualizar" (o build lê via export CSV, SOMENTE LEITURA).
SPREADSHEET_ID = "1F8J_omHS6dB7mmW6uFBpDSNR1Mg4ba5V-5VYlcnRMc4"   # Meta Ads: abas "QUERIES DTL | META" + "QUERIES DTL RETROATIVO"
# Opcional: se a lista de Compradores estiver em OUTRA planilha, coloque o ID
# dela aqui. Vazio = Compradores na mesma planilha do Meta Ads (padrão).
# Compradores fica em planilha separada (aba "hotmart").
SPREADSHEET_ID_SALES = "1_Er3ILbAY4ntIWL6Dxw_bvqDSqDfl36yAquz_RkbBOE"
GID_META = "0"              # QUERIES DTL | META
GID_SALES = "1313255428"    # hotmart

# Opcional: Meta Ads vindo de VÁRIAS abas, cada uma com seu intervalo de datas
# (AAAA-MM-DD, inclusivo) — linhas fora do intervalo da aba são descartadas,
# para as abas não se sobreporem. Vazio = só a aba GID_META, sem filtro.
# "sid" opcional (padrão = SPREADSHEET_ID).
META_SOURCES = [
    {"gid": "0",          "desde": "2026-11-26"},   # QUERIES DTL | META (de 26/11/2026 em diante)
    {"gid": "1051924679", "ate":   "2026-11-25"},   # QUERIES DTL RETROATIVO (antes de 26/11/2026)
]

# Opcional: gasto lançado À MÃO para anúncios que a consulta da planilha do Meta
# deixou de fora. Uma linha por dia (gasto SEM imposto, como no Gerenciador).
# Só vale enquanto a planilha não trouxer NENHUMA linha daquele par
# campanha+anúncio — quando a consulta for corrigida, a planilha volta a mandar
# sozinha (não conta 2x). A dash avisa que há gasto manual (alerta na topbar).
_CP13 = "DTL | E4-VEN | P2-FRIO | VND | CBO | 2026-12-19 | CP13 | CA01 | BID CAP | 1-1-4 | AD030 /AD055 /AD060 /AD061 |  PRE ESCALA"
_CP13_AD061_SET = "AUTO | ALL | | BR | Aberto ADV | AD061 - CP13"
META_MANUAL_ROWS = [
    # AD_061 da CP13: R$ 6.889,31 acumulado no Gerenciador (19/12 a 28/12/2026),
    # informado pelo cliente em 28/12/2026 SEM divisão por dia. Dividido por igual
    # entre 19 e 23/12 (dias com venda desse anúncio). Troque pelos valores diários
    # reais quando tiver, ou apague quando a planilha trouxer o anúncio.
    {"dia": "2026-12-19", "campanha": _CP13, "conjunto": _CP13_AD061_SET, "anuncio": "AD_061_trader_Lucrativo", "gasto": 1377.86},
    {"dia": "2026-12-20", "campanha": _CP13, "conjunto": _CP13_AD061_SET, "anuncio": "AD_061_trader_Lucrativo", "gasto": 1377.86},
    {"dia": "2026-12-21", "campanha": _CP13, "conjunto": _CP13_AD061_SET, "anuncio": "AD_061_trader_Lucrativo", "gasto": 1377.86},
    {"dia": "2026-12-22", "campanha": _CP13, "conjunto": _CP13_AD061_SET, "anuncio": "AD_061_trader_Lucrativo", "gasto": 1377.86},
    {"dia": "2026-12-23", "campanha": _CP13, "conjunto": _CP13_AD061_SET, "anuncio": "AD_061_trader_Lucrativo", "gasto": 1377.87},
]

# Opcional: gasto de UM DIA inteiro informado à mão (consulta no Gerenciador),
# para quando a planilha do Meta trava no meio do dia. Para cada data, a lista
# substitui o gasto da planilha naquele dia, anúncio a anúncio (casa por CP + nº do
# anúncio; impressões/cliques da planilha são mantidos). Anúncio da planilha fora
# da lista fica com gasto 0 nesse dia. Só vale enquanto o total da planilha no dia
# for MENOR que o total informado: quando a planilha alcança, ela volta a mandar.
# Valores SEM imposto. (cp, anúncio, gasto)
META_DAY_OVERRIDE = {
    # 29/12/2026 — planilha parada em R$ 734,87 desde ~16h; total do Gerenciador
    # informado pelo cliente: CA01 R$ 3.422,62 (CA04 pausada, R$ 0).
    "2026-12-29": [
        ("CP28", "AD055", 19.17), ("CP28", "AD061", 428.10), ("CP28", "AD111", 8.99),
        ("CP27", "AD111", 9.82), ("CP27", "AD103", 187.87), ("CP27", "AD106", 22.84),
        ("CP26", "AD097", 149.92), ("CP26", "AD098", 12.07), ("CP26", "AD099", 114.66), ("CP26", "AD055", 62.77),
        ("CP25", "AD089", 26.75), ("CP25", "AD088", 3.85), ("CP25", "AD095", 2.61), ("CP25", "AD092", 0.39),
        ("CP25", "AD087", 1082.58), ("CP25", "AD090", 2.47), ("CP25", "AD091", 124.14), ("CP25", "AD093", 10.22),
        ("CP25", "AD096", 0.61),
        ("CP24", "AD103", 66.26), ("CP24", "AD100", 0.20), ("CP24", "AD105", 3.72), ("CP24", "AD101", 1.23),
        ("CP24", "AD107", 5.95), ("CP24", "AD102", 0.80), ("CP24", "AD106", 93.79), ("CP24", "AD104", 18.71),
        ("CP23", "AD114", 176.24), ("CP23", "AD108", 1.65), ("CP23", "AD110", 0.06), ("CP23", "AD113", 3.67),
        ("CP23", "AD109", 3.32), ("CP23", "AD116", 2.58), ("CP23", "AD112", 0.73), ("CP23", "AD115", 63.48),
        ("CP23", "AD111", 24.73), ("CP23", "AD117", 0.28),
        ("CP07", "AD055", 312.13),
        ("CP05", "AD055", 373.26),
    ],
}

# ==========================================================================
# 2) REGRAS DE NEGÓCIO
# ==========================================================================
# Fator de imposto aplicado sobre o gasto do Meta Ads quando o toggle
# "Imposto Meta" estiver ligado. Use 1.0 se o cliente não tiver imposto.
TAX_FACTOR = 1.1385

# Produto principal do funil (base de Vendas/CAC/ConvCHK/Ticket). Casamento
# por PREFIXO sobre o nome NORMALIZADO (sem acento, minúsculas) da coluna
# Produto da planilha de Compradores — escreva sem acento e em minúsculas.
MAIN_PRODUCT_PREFIX = "trader lucrativo"   # "Trader Lucrativo - Método Hermann Greb" (front)

# Qual coluna UTM da planilha de Compradores carrega o Ad Name do Meta:
# "utm_content", "utm_term" ou "utm_medium". Depende do parametrizador de URL
# dos anúncios do cliente — CONFIRA nos dados antes de assumir: a coluna que
# não carrega o anúncio costuma trazer o posicionamento (Instagram_Feed/Stories),
# e casar pela coluna errada zera as atribuições.
AD_UTM_COLUMN = "utm_content"   # verificado: UTM Content = Ad Name (237 valores batem; demais colunas 0)

# A planilha de Compradores tem uma coluna de status de pagamento confiável?
# SIM -> False (o build filtra por is_paid()). NÃO (toda linha já é uma compra
# concretizada) -> True (conta todas as linhas como venda paga).
COUNT_ALL_AS_PAID = False

# Status (normalizados: sem acento, minúsculas) que contam como venda. Vazio =
# regra genérica de is_paid() no build.py. Neste cliente a Hotmart grava a
# MESMA venda 2x: uma linha APPROVED e, após a garantia, outra COMPLETED —
# contar só "approved" evita a duplicidade.
PAID_STATUSES = ("approved",)

# Produtos pós-front (prefixo do nome normalizado). Compras desses produtos
# sem UTM própria herdam a campanha/conjunto/anúncio da compra FRONT do mesmo
# e-mail. Vazio = produto não usado.
UPSELL_PREFIX = "dna expert 6"                      # DNA Expert 6 meses
DOWNSELL_PREFIX = "dna expert 3"                    # DNA Expert 3 meses
ASCENSAO_PREFIX = "sala educacional dna do trader"  # Sala Educacional DNA do Trader
# Cruzar pelo e-mail do comprador com a compra do produto principal.
LINK_BY_EMAIL = True

# ==========================================================================
# 3) RÓTULOS EXIBIDOS NA INTERFACE
# ==========================================================================
CLIENT_NAME = "Hermann Greb"
CLIENT_SUB = "Funil VSL"
TAX_LABEL = "Imposto Meta ×1,1385"
MAIN_PRODUCT = "Trader Lucrativo (Front)"

# ==========================================================================
# 4) METAS (aba Relatórios) — código de cor de CAC/ROAS
# ==========================================================================
#   • ROAS: quanto MAIOR, melhor  -> desempenho = roas / ROAS_TARGET
#   • CAC : quanto MENOR, melhor  -> desempenho = CAC_TARGET / cac
# Faixas (sobre o desempenho): <REPORT_BAND_LOW vermelho · até 0,99 amarelo ·
#   até REPORT_BAND_HIGH verde · acima disso azul-ciano.
# CAC alvo: ROAS alvo 2,0 sobre o ticket do front (R$ 297) -> R$ 148,50.
CAC_TARGET = 148.5
ROAS_TARGET = 2.0
REPORT_BAND_LOW = 0.70
REPORT_BAND_HIGH = 1.30

# ==========================================================================
# 5) IA INSIGHTS (Cloudflare Worker) — ver SETUP-IA.md
# ==========================================================================
# URL pública do Worker (não é secreta). Vazio = aba IA Insights indisponível.
# Preencher depois de publicar o Worker (checklist do CLAUDE.md).
# Preencher depois do deploy do Worker "hermann-trader-lucrativo-ia-insights".
IA_WORKER_URL = ""
