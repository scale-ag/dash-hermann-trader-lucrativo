#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dashboard de Controle de Tráfego Pago — Funil VSL/tráfego direto (Meta Ads × Compradores).
Os valores do cliente (planilha, produto, taxa, rótulos, metas, worker da IA)
ficam em `build/config.py` — veja `build/config.example.py` para o modelo e
comentários de cada campo. Este arquivo (build.py) é a ENGINE, genérica para
qualquer cliente; não deve ser editado por cliente.

Lê duas abas de uma planilha Google (export CSV público) e emite os REGISTROS
BRUTOS (meta[] / sales[]) dentro do HTML. Todo o cálculo/filtro/gráfico roda no
navegador (ver build/template.html). Somente leitura; nunca escreve nas planilhas.

Funil VSL / tráfego direto — não há etapa de "Leads"/"MQL":
    Gasto → Impressões → Cliques → Page Views → Checkouts → Vendas → Faturamento

Teste local: python build/build.py --meta-file meta.csv --sales-file sales.csv --out dist/index.html
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
import unicodedata
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta

try:
    import config as cfg
except ImportError:
    sys.exit(
        "ERRO: build/config.py não encontrado.\n"
        "Copie o modelo e preencha os valores do cliente:\n"
        "    cp build/config.example.py build/config.py\n"
        "Veja os comentários em cada campo de build/config.example.py."
    )

_REQUIRED = ("SPREADSHEET_ID", "GID_META", "GID_SALES", "MAIN_PRODUCT_PREFIX",
             "CLIENT_NAME", "MAIN_PRODUCT")
_missing = [name for name in _REQUIRED if not getattr(cfg, name, "")]
if _missing:
    sys.exit(
        "ERRO: build/config.py está com campo(s) obrigatório(s) vazio(s): "
        + ", ".join(_missing) + ".\n"
        "Preencha build/config.py antes de rodar o build (ver build/config.example.py)."
    )

# Template: qualquer campo de texto que ainda tenha o marcador <<PREENCHER ...>>
# interrompe o build com uma mensagem clara (em vez de um 404 da planilha).
_pendentes = [name for name in dir(cfg)
              if name.isupper() and isinstance(getattr(cfg, name), str)
              and "<<PREENCHER" in getattr(cfg, name)]
if _pendentes:
    sys.exit(
        "ERRO: build/config.py ainda tem marcador(es) <<PREENCHER>> em: "
        + ", ".join(sorted(_pendentes)) + ".\n"
        "Siga o CHECKLIST DE NOVO CLIENTE no topo do CLAUDE.md."
    )

SPREADSHEET_ID = cfg.SPREADSHEET_ID
# Compradores pode estar em OUTRA planilha (cliente com 2 arquivos separados).
# Ausente/vazio -> mesma planilha do Meta Ads (comportamento original).
SPREADSHEET_ID_SALES = getattr(cfg, "SPREADSHEET_ID_SALES", "") or SPREADSHEET_ID
GID_META = cfg.GID_META
GID_SALES = cfg.GID_SALES
TAX_FACTOR = cfg.TAX_FACTOR
MAIN_PRODUCT_PREFIX = cfg.MAIN_PRODUCT_PREFIX
COUNT_ALL_AS_PAID = cfg.COUNT_ALL_AS_PAID
CLIENT_NAME = cfg.CLIENT_NAME
CLIENT_SUB = cfg.CLIENT_SUB
TAX_LABEL = cfg.TAX_LABEL
MAIN_PRODUCT = cfg.MAIN_PRODUCT
CAC_TARGET = cfg.CAC_TARGET
ROAS_TARGET = cfg.ROAS_TARGET
REPORT_BAND_LOW = cfg.REPORT_BAND_LOW
REPORT_BAND_HIGH = cfg.REPORT_BAND_HIGH
IA_WORKER_URL = cfg.IA_WORKER_URL
# Status que contam como venda (normalizados). Vazio -> regra genérica is_paid().
PAID_STATUSES = tuple(getattr(cfg, "PAID_STATUSES", ()) or ())
# Produtos pós-front (prefixos normalizados) e vínculo por e-mail com o front.
UPSELL_PREFIX = getattr(cfg, "UPSELL_PREFIX", "") or ""
DOWNSELL_PREFIX = getattr(cfg, "DOWNSELL_PREFIX", "") or ""
ASCENSAO_PREFIX = getattr(cfg, "ASCENSAO_PREFIX", "") or ""
LINK_BY_EMAIL = bool(getattr(cfg, "LINK_BY_EMAIL", False))
# Qual coluna UTM da planilha de Compradores carrega o Ad Name do Meta.
# Varia por cliente conforme o parametrizador de URL usado no anuncio:
# uns mandam o nome do anuncio em utm_content, outros em utm_term (e ai o
# utm_content costuma trazer o POSICIONAMENTO). Ausente/vazio -> utm_content
# (padrao do template). Casar pela coluna errada zera as atribuicoes.
_AD_UTM_VALIDAS = ("utm_content", "utm_term", "utm_medium")
AD_UTM_COLUMN = getattr(cfg, "AD_UTM_COLUMN", "") or "utm_content"
if AD_UTM_COLUMN not in _AD_UTM_VALIDAS:
    sys.exit(
        f"ERRO: AD_UTM_COLUMN={AD_UTM_COLUMN!r} em build/config.py nao e valido.\n"
        "Use um de: " + ", ".join(_AD_UTM_VALIDAS) + "."
    )

EXPORT_URL = "https://docs.google.com/spreadsheets/d/{sid}/export?format=csv&gid={gid}"
GVIZ_URL = "https://docs.google.com/spreadsheets/d/{sid}/gviz/tq?tqx=out:csv&headers=1&gid={gid}"
META_SOURCES = list(getattr(cfg, "META_SOURCES", None) or [])
META_MANUAL_ROWS = list(getattr(cfg, "META_MANUAL_ROWS", None) or [])
META_DAY_OVERRIDE = dict(getattr(cfg, "META_DAY_OVERRIDE", None) or {})
# Vendas com UTM do Meta nos últimos N dias que não acham gasto na planilha viram alerta.
ALERT_DAYS = int(getattr(cfg, "ALERT_DAYS", 21) or 21)
META_CSV_URL = EXPORT_URL.format(sid=SPREADSHEET_ID, gid=GID_META)
SALES_CSV_URL = EXPORT_URL.format(sid=SPREADSHEET_ID_SALES, gid=GID_SALES)
BRT = timezone(timedelta(hours=-3))   # horário de Brasília (exibição)


# --------------------------------------------------------------------------- #
# Leitura (só leitura das planilhas)
# --------------------------------------------------------------------------- #
def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "dash-vsl-bot/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_csv(url: str) -> list[list[str]]:
    try:
        raw = _get(url)
    except urllib.error.HTTPError:
        raw = "<html>"   # login do Google (401) -> tenta o gviz abaixo
    # Planilha com "download desativado para leitores": o /export redireciona
    # para o login do Google (HTML). Cai para o endpoint gviz, que continua
    # entregando o CSV da aba com o link público de visualização.
    if raw.lstrip()[:15].lower().startswith(("<!doctype", "<html")):
        m = re.search(r"/spreadsheets/d/([^/]+)/export\?format=csv&gid=(\d+)", url)
        if not m:
            sys.exit(f"ERRO: a planilha não devolveu CSV ({url}). Confira o compartilhamento.")
        raw = _get(GVIZ_URL.format(sid=m.group(1), gid=m.group(2)))
        if raw.lstrip()[:15].lower().startswith(("<!doctype", "<html")):
            sys.exit(f"ERRO: a planilha não devolveu CSV ({url}). Confira se está "
                     "'Qualquer pessoa com o link pode visualizar'.")
    return list(csv.reader(io.StringIO(raw)))


def read_csv_file(path: str) -> list[list[str]]:
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.reader(f))


def load_rows(url: str, local: str | None) -> list[list[str]]:
    return read_csv_file(local) if local else fetch_csv(url)


def load_meta_rows(local: str | None) -> list[list[str]]:
    """Linhas do Meta Ads. Com META_SOURCES (config), junta várias abas, cada uma
    restrita ao seu intervalo [desde, ate] pela coluna de data — sem sobreposição.
    --meta-file (teste local) continua lendo um único CSV, sem filtro."""
    if local or not META_SOURCES:
        return load_rows(META_CSV_URL, local)
    header, out = None, []
    for src in META_SOURCES:
        rows = fetch_csv(EXPORT_URL.format(sid=src.get("sid") or SPREADSHEET_ID, gid=src["gid"]))
        if not rows:
            continue
        h = rows[0]
        if header is None:
            header = h
        # reordena as colunas desta aba na ordem do cabeçalho da primeira (casa por nome)
        hn = [norm(x) for x in h]
        pos = [hn.index(norm(c)) if norm(c) in hn else None for c in header]
        di = next((i for i, x in enumerate(hn) if x in ("day", "dia", "data", "date")), 0)
        lo, hi = src.get("desde") or "0000-00-00", src.get("ate") or "9999-99-99"
        kept = 0
        for r in rows[1:]:
            d = parse_date(r[di] if di < len(r) else "")
            if not d or not (lo <= d <= hi):
                continue
            out.append([(r[p] if p is not None and p < len(r) else "") for p in pos])
            kept += 1
        print(f"  meta gid {src['gid']}: {kept} linhas ({lo} a {hi})")
    return [header or []] + out


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def norm(s: str | None) -> str:
    return strip_accents((s or "").strip().lower())


def to_float(v) -> float:
    if v is None:
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[^\d,.\-]", "", str(v).strip())
    if not s:
        return 0.0
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0


def parse_date(v: str) -> str | None:
    if not v:
        return None
    s = str(v).strip()
    if not s:
        return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    # DD-MM-AAAA ou DD/MM/AAAA, com ou sem hora (a hora é ignorada).
    m = re.match(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})\b", s)
    if m:
        try:
            return datetime(int(m.group(3)), int(m.group(2)), int(m.group(1))).strftime("%Y-%m-%d")
        except ValueError:
            pass
    for fmt in ("%d/%m/%Y", "%m/%d/%Y", "%d/%m/%y", "%b %d, %Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def mkey(s: str | None) -> str:
    """Chave de casamento venda x Meta: norm() + '+' vira espaço (UTM com espaço
    codificado como '+', ex. 'DTL+ | +E4-VEN+') + espaços colapsados."""
    return re.sub(r"\s+", " ", norm(s).replace("+", " ")).strip()


# A Hotmart CORTA o UTM Campaign de nomes longos (71/75/79... caracteres). Se o
# par exato não existe, aceita campanha do Meta que COMEÇA com o UTM recebido
# (mínimo de caracteres abaixo) + anúncio exato — só quando há UMA campanha possível.
MIN_TRUNC_CAMP = 20
# O UTM Content (Ad Name) também chega CORTADO quando o nome do anúncio é longo
# (ex. 'AD_103_..._55e-parei-o-video-nessa-part'). Último recurso: campanha
# (exata ou cortada) + anúncio do Meta que COMEÇA com o UTM recebido, só quando
# há UM par campanha+anúncio possível; a venda passa a usar o Ad Name completo.
MIN_TRUNC_AD = 20


def is_test_row(rowtext: str) -> bool:
    return "<test lead" in rowtext.lower()


def is_paid(status: str) -> bool:
    """Considera venda apenas status pago/aprovado. Sem coluna Status -> conta."""
    sn = norm(status)
    if PAID_STATUSES:
        return sn in PAID_STATUSES
    if not sn:
        return True
    return any(k in sn for k in ("pag", "aprov", "paid", "conclu", "complet", "ativ"))


def is_main_product(prod: str) -> bool:
    return norm(prod).startswith(MAIN_PRODUCT_PREFIX)


def product_kind(prod: str) -> str:
    """front | up (upsell) | down (downsell) | asc (ascensão) | other."""
    p = norm(prod)
    if MAIN_PRODUCT_PREFIX and p.startswith(MAIN_PRODUCT_PREFIX):
        return "front"
    for kind, pref in (("up", UPSELL_PREFIX), ("down", DOWNSELL_PREFIX), ("asc", ASCENSAO_PREFIX)):
        if pref and p.startswith(pref):
            return kind
    return "other"


# ----- Local da venda a partir do telefone (só UF/país — sem o número) ----- #
_DDD_UF = {}
for _uf, _ddds in {
    "SP": "11 12 13 14 15 16 17 18 19", "RJ": "21 22 24", "ES": "27 28",
    "MG": "31 32 33 34 35 37 38", "PR": "41 42 43 44 45 46", "SC": "47 48 49",
    "RS": "51 53 54 55", "DF": "61", "GO": "62 64", "TO": "63", "MT": "65 66",
    "MS": "67", "AC": "68", "RO": "69", "BA": "71 73 74 75 77", "SE": "79",
    "PE": "81 87", "AL": "82", "PB": "83", "RN": "84", "CE": "85 88", "PI": "86 89",
    "PA": "91 93 94", "AM": "92 97", "RR": "95", "AP": "96", "MA": "98 99",
}.items():
    for _d in _ddds.split():
        _DDD_UF[_d] = _uf
# Códigos de país (mais longos primeiro na busca). Só os que costumam aparecer.
_DIAL = {"1": "US", "351": "PT", "44": "GB", "34": "ES", "39": "IT", "49": "DE", "33": "FR",
         "41": "CH", "32": "BE", "31": "NL", "353": "IE", "54": "AR", "598": "UY",
         "595": "PY", "56": "CL", "57": "CO", "52": "MX", "51": "PE", "591": "BO",
         "593": "EC", "58": "VE", "60": "MY", "61": "AU", "81": "JP", "244": "AO",
         "258": "MZ", "27": "ZA", "971": "AE", "972": "IL", "47": "NO", "46": "SE",
         "45": "DK", "48": "PL", "43": "AT", "64": "NZ", "65": "SG", "86": "CN"}


def loc_from_phone(p: str) -> str:
    """'BR-SP' para telefone brasileiro (pelo DDD), 'PT'/'US'… para o exterior,
    '' quando não dá para saber. Nunca devolve o número."""
    d = re.sub(r"\D", "", p or "")
    if (p or "").strip().startswith("+") and not d.startswith("55"):
        for n in (3, 2, 1):
            if d[:n] in _DIAL:
                return _DIAL[d[:n]]
        return ""
    if len(d) in (12, 13) and d.startswith("55"):
        d = d[2:]
    if len(d) in (10, 11) and d[:2] in _DDD_UF:
        return "BR-" + _DDD_UF[d[:2]]
    for n in (3, 2, 1):
        if len(d) >= 9 and d[:n] in _DIAL:
            return _DIAL[d[:n]]
    return ""


# ----- Máscara de PII (a página publicada é pública) ----- #
def mask_email(e: str) -> str:
    e = (e or "").strip()
    if "@" not in e:
        return "—"
    user, dom = e.split("@", 1)
    keep = user[:2] if len(user) > 2 else user[:1]
    return f"{keep}****@{dom}"


def first_last_initial(name: str) -> str:
    parts = (name or "").strip().split()
    if not parts:
        return "—"
    return parts[0] if len(parts) == 1 else f"{parts[0]} {parts[-1][:1]}."


# --------------------------------------------------------------------------- #
# Indexação de colunas (por nome, com fallback posicional)
# --------------------------------------------------------------------------- #
def header_index(header, wanted, fallback):
    idx = {}
    hn = [norm(h) for h in header]
    for key, aliases in wanted.items():
        found = None
        for a in aliases:
            a = norm(a)
            for i, h in enumerate(hn):
                if h == a or (a and a in h):
                    found = i
                    break
            if found is not None:
                break
        idx[key] = found if found is not None else fallback.get(key)
    return idx


def cell(row, i):
    if i is None or i < 0 or i >= len(row):
        return ""
    return (row[i] or "").strip()



SIGLA_KEY = norm(getattr(cfg, "SIGLA", "") or "dtl")  # prefixo (normalizado) do UTM Campaign do funil


def build_alertas(rows, manual_used, now_brt):
    """Vendas recentes com UTM do funil que não acham gasto na planilha do Meta,
    agrupadas por campanha+anúncio, e o gasto lançado à mão que está em uso.
    Também vira aviso no log do GitHub Actions (::warning::)."""
    lim = (now_brt - timedelta(days=ALERT_DAYS)).strftime("%Y-%m-%d")
    grp = {}
    for r in rows:
        if not r.get("miss") or not r["d"] or r["d"] < lim:
            continue
        k = (r["miss"], r["camp"], r["ad"])
        g = grp.setdefault(k, {"tipo": r["miss"], "camp": r["camp"], "ad": r["ad"],
                               "vendas": 0, "de": r["d"], "ate": r["d"]})
        g["vendas"] += 1
        g["de"], g["ate"] = min(g["de"], r["d"]), max(g["ate"], r["d"])
    out = sorted(grp.values(), key=lambda g: (-g["vendas"], g["camp"]))
    man = {}
    for mr in manual_used:
        k = (mr.get("campanha"), mr.get("anuncio"))
        m = man.setdefault(k, {"tipo": "manual", "camp": k[0], "ad": k[1], "gasto": 0.0,
                               "de": mr.get("dia"), "ate": mr.get("dia")})
        m["gasto"] = round(m["gasto"] + to_float(mr.get("gasto")), 2)
        m["de"], m["ate"] = min(m["de"], mr.get("dia")), max(m["ate"], mr.get("dia"))
    out += list(man.values())
    for a in out:
        if a["tipo"] == "manual":
            msg = f"Gasto MANUAL em uso: {a['ad']} | {a['camp'][:90]} | R$ {a['gasto']:.2f} ({a['de']} a {a['ate']})"
        else:
            o = "anuncio sem linha" if a["tipo"] == "anuncio" else "campanha sem linha"
            msg = (f"Planilha do Meta: {o} | {a['camp'][:90]} | {a['ad'][:60]} | "
                   f"{a['vendas']} venda(s) {a['de']} a {a['ate']} sem gasto")
        print(f"::warning title=Dados do Meta::{msg}", file=sys.stderr)
    return out


def _cp_re(cp):
    m = re.search(r"(\d+)", cp or "")
    return re.compile(r"\|\s*CP0*%s\s*\|" % (m.group(1) if m else "x"), re.I)


def _ad_num(name):
    m = re.search(r"AD_?0*(\d+)", name or "", re.I)
    return m.group(1) if m else None


def apply_day_override(meta_rows, midx):
    """META_DAY_OVERRIDE: troca o gasto do dia pelo informado à mão (ver config).
    Devolve a lista de dias aplicados, para o alerta."""
    used_days = []
    if not META_DAY_OVERRIDE or len(meta_rows) < 2:
        return used_days
    width = len(meta_rows[0])
    for day, items in META_DAY_OVERRIDE.items():
        drows = [r for r in meta_rows[1:] if parse_date(cell(r, midx["day"])) == day]
        sheet_tot = sum(to_float(cell(r, midx["spent"])) for r in drows)
        man_tot = round(sum(g for _, _, g in items), 2)
        if sheet_tot >= man_tot - 0.5:
            continue  # planilha já alcançou: ela manda
        taken = set()
        for cp, ad, g in items:
            rx, num = _cp_re(cp), _ad_num(ad)
            hit = next((r for r in drows if id(r) not in taken and rx.search(cell(r, midx["campaign"]) or "")
                        and _ad_num(cell(r, midx["ad"])) == num), None)
            if hit is None:
                # anúncio sem linha hoje: usa o nome real da campanha/anúncio de outro dia
                ref = next((r for r in reversed(meta_rows[1:]) if rx.search(cell(r, midx["campaign"]) or "")
                            and _ad_num(cell(r, midx["ad"])) == num), None)
                camp_ref = ref or next((r for r in reversed(meta_rows[1:]) if rx.search(cell(r, midx["campaign"]) or "")), None)
                hit = [""] * width
                hit[midx["day"]] = day
                hit[midx["campaign"]] = cell(camp_ref, midx["campaign"]) if camp_ref else cp
                hit[midx["adset"]] = cell(ref or camp_ref, midx["adset"]) if (ref or camp_ref) else "(sem conjunto)"
                hit[midx["ad"]] = cell(ref, midx["ad"]) if ref else ad
                meta_rows.append(hit)
            hit[midx["spent"]] = f"{g:.2f}"
            taken.add(id(hit))
        for r in drows:
            if id(r) not in taken:
                r[midx["spent"]] = "0"
        used_days.append({"tipo": "manual_dia", "camp": "", "ad": "", "de": day, "ate": day,
                          "gasto": man_tot, "planilha": round(sheet_tot, 2)})
        print(f"::warning title=Dados do Meta::Gasto de {day} lançado à mão: R$ {man_tot:.2f} "
              f"(planilha tinha R$ {sheet_tot:.2f})", file=sys.stderr)
    return used_days

# --------------------------------------------------------------------------- #
# Processamento -> registros brutos
# --------------------------------------------------------------------------- #
def process(meta_rows, sales_rows):
    # ---------------- Aba META ADS ----------------
    # Colunas reais: Day · Campaign Name · Ad Set Name · Ad Name · Amount Spent ·
    #   Impressions · Link Clicks · Landing Page Views · Checkouts Initiated · ...
    mheader = meta_rows[0] if meta_rows else []
    midx = header_index(
        mheader,
        {"day": ["day", "data"], "campaign": ["campaign name", "campaign"],
         "adset": ["ad set name", "adset", "ad set"], "ad": ["ad name"],
         "spent": ["amount spent", "valor gasto", "gasto"], "impr": ["impressions", "impress"],
         "clicks": ["link clicks", "clicks", "cliques"],
         "pv": ["landing page views", "page views", "pageview", "landing"],
         "ck": ["checkouts initiated", "checkouts", "initiate checkout", "checkout"],
         # Alcance (Reach) — base da Frequência = Impressões ÷ Alcance.
         "reach": ["reach", "alcance"],
         # Link do criativo no Instagram (coluna acrescentada pelo cliente na aba
         # Meta Ads). Usada na aba Relatórios (Top/Piores anúncios) para linkar o
         # anúncio. Aliases cobrem variações do cabeçalho.
         "link": ["creative instagram permalink", "instagram permalink", "permalink",
                  "creative link", "link do anuncio", "link do criativo"]},
        {"day": 0, "campaign": 1, "adset": 2, "ad": 3, "spent": 4, "impr": 5,
         "clicks": 6, "pv": 7, "ck": 8},
    )

    # Gasto lançado à mão (META_MANUAL_ROWS): só entra se a planilha não tiver
    # NENHUMA linha do par campanha+anúncio (planilha corrigida = manual ignorado).
    meta_rows = [list(r) for r in meta_rows]
    day_override = apply_day_override(meta_rows, midx)
    manual_used = []
    if META_MANUAL_ROWS and mheader:
        have = {(mkey(cell(r, midx["campaign"])), mkey(cell(r, midx["ad"]))) for r in meta_rows[1:]}
        meta_rows = list(meta_rows)
        for mr in META_MANUAL_ROWS:
            k = (mkey(mr.get("campanha")), mkey(mr.get("anuncio")))
            if k in have:
                continue
            r = [""] * len(mheader)
            for f, v in (("day", mr.get("dia")), ("campaign", mr.get("campanha")),
                         ("adset", mr.get("conjunto")), ("ad", mr.get("anuncio")),
                         ("spent", str(mr.get("gasto", 0)))):
                if midx.get(f) is not None and midx[f] < len(r):
                    r[midx[f]] = v or ""
            meta_rows.append(r)
            manual_used.append(mr)

    meta = []
    # (campanha, anúncio) normalizados -> (campanha, conjunto) reais do Meta.
    # A chave inclui a CAMPANHA porque o mesmo nome de anúncio (ex. "AD01") se
    # repete em campanhas diferentes; casar só pelo nome do anúncio atribuiria a
    # venda à campanha errada. Guardar os nomes
    # do Meta também alinha a venda à mesma linha do gasto nas tabelas.
    ad_map = {}
    ad_full = {}  # (camp, anúncio) normalizados -> Ad Name como está no Meta
    camp_ads, camp_names, camp_sets = {}, {}, {}  # campanha normalizada -> anúncios / nome / conjuntos
    # Anúncio (nome, ex. "AD01") -> 1 permalink do Instagram. "Qualquer um
    # correlato" ao anúncio serve (o mesmo criativo pode rodar em várias
    # campanhas); guardamos o primeiro link não-vazio encontrado.
    ad_links = {}
    for row in meta_rows[1:]:
        if not any((c or "").strip() for c in row):
            continue
        if is_test_row(" ".join(str(c) for c in row)):
            continue
        camp = cell(row, midx["campaign"]) or "(sem campanha)"
        adset = cell(row, midx["adset"]) or "(sem conjunto)"
        ad = cell(row, midx["ad"]) or "(sem anúncio)"
        key = (mkey(camp), mkey(ad))
        if key not in ad_map:
            ad_map[key] = (camp, adset)
            ad_full[key] = ad
        camp_ads.setdefault(key[0], set()).add(key[1])
        camp_names.setdefault(key[0], camp)
        if adset not in camp_sets.setdefault(key[0], []):
            camp_sets[key[0]].append(adset)
        link = cell(row, midx["link"])
        if link and ad not in ad_links:
            ad_links[ad] = link
        meta.append({
            "d": parse_date(cell(row, midx["day"])),
            "camp": camp, "adset": adset, "ad": ad,
            "sp": round(to_float(cell(row, midx["spent"])), 4),
            "im": to_float(cell(row, midx["impr"])),
            "cl": to_float(cell(row, midx["clicks"])),
            "pv": to_float(cell(row, midx["pv"])),
            "ck": to_float(cell(row, midx["ck"])),
            "rc": to_float(cell(row, midx["reach"])),
        })

    # ---------------- Aba COMPRADORES ----------------
    # Colunas reais: Data de Criação · Cliente / Nome · Cliente / E-mail · Produto ·
    #   Valor da Venda · UTM Content · UTM Campaign · UTM Medium · UTM Source · Status
    sheader = sales_rows[0] if sales_rows else []
    sidx = header_index(
        sheader,
        {"created": ["data de criacao", "data", "created", "created_time"],
         "name": ["cliente / nome", "nome", "full_name"],
         "email": ["cliente / e-mail", "e-mail", "email"],
         "prod": ["produto", "product"],
         "phone": ["telefone", "celular", "phone", "whatsapp"],
         # Receita do funil = coluna "Faturamento" (Valor + orderbumps por comprador),
         # por isso "faturamento" vem ANTES de "valor" nos aliases.
         "val": ["faturamento", "valor da venda", "valor", "value", "amount"],
         "utm_content": ["utm content", "utm_content"],
         "utm_term": ["utm term", "utm_term"],
         "utm_campaign": ["utm campaign", "utm_campaign"],
         "utm_medium": ["utm medium", "utm_medium"],
         "status": ["status"]},
        # Fallback posicional só p/ colunas que existem nesta planilha
        # (Produto·Nome·Email·Data·Valor·Taxas·Faturamento). Sem fallback p/
        # utm_*/status: a planilha não tem essas colunas, então ausência -> vazio
        # (evita casar por posição com Taxas/Faturamento). Se um dia houver colunas
        # UTM nomeadas, o match por nome acima as detecta normalmente.
        {"created": 3, "name": 1, "email": 2, "prod": 0, "val": 6},
    )

    # 1ª passada: linhas pagas + atribuição própria (UTM campanha+anúncio).
    rows = []
    for row in sales_rows[1:]:
        if not any((c or "").strip() for c in row):
            continue
        if is_test_row(" ".join(str(c) for c in row)):
            continue
        if not COUNT_ALL_AS_PAID and not is_paid(cell(row, sidx["status"])):
            continue
        prod = cell(row, sidx["prod"])
        # O identificador do anúncio no Meta (Ad Name) vem da coluna UTM apontada
        # por AD_UTM_COLUMN em build/config.py.
        ad = cell(row, sidx[AD_UTM_COLUMN]) or "(sem anúncio)"
        sale_camp = cell(row, sidx["utm_campaign"]) or "(sem campanha)"
        # Match com o Meta = campanha + anúncio juntos (o mesmo Ad Name se repete
        # entre campanhas; casar só pelo anúncio atribui a venda à campanha errada).
        ck, ak = mkey(sale_camp), mkey(ad)
        meta_hit = ad_map.get((ck, ak))
        miss = None
        if meta_hit is None and len(ck) >= MIN_TRUNC_CAMP:
            cands = {v for (mc, ma), v in ad_map.items() if ma == ak and mc.startswith(ck)}
            if len({c for c, _ in cands}) == 1:
                meta_hit = sorted(cands)[0]
        if meta_hit is None and len(ak) >= MIN_TRUNC_AD:
            keys = {(mc, ma) for (mc, ma) in ad_map
                    if ma.startswith(ak)
                    and (mc == ck or (len(ck) >= MIN_TRUNC_CAMP and mc.startswith(ck)))}
            if len(keys) == 1:
                k1 = keys.pop()
                meta_hit, ad = ad_map[k1], ad_full[k1]
        # Campanha existe no Meta mas o anúncio NÃO aparece na planilha do Meta
        # (a consulta deixou o anúncio de fora — ex. AD_061 na CP13): a venda conta
        # na campanha real (gasto 0 nesse anúncio até a planilha trazer a linha).
        if meta_hit is None and ak and ad != "(sem anúncio)":
            cks = {mc for mc in camp_ads
                   if mc == ck or (len(ck) >= MIN_TRUNC_CAMP and mc.startswith(ck))}
            if len(cks) == 1:
                mc = cks.pop()
                if not any(ma.startswith(ak) or ak.startswith(ma) for ma in camp_ads[mc]):
                    sets = camp_sets[mc]
                    um = re.sub(r"\s+", " ", (cell(row, sidx["utm_medium"]) or "").replace("+", " ")).strip()
                    adset = sets[0] if len(sets) == 1 else (um or "(sem conjunto)")
                    meta_hit = (camp_names[mc], adset)
                    miss = "anuncio"
        if meta_hit is not None:
            camp, adset = meta_hit
        else:
            camp = sale_camp
            adset = cell(row, sidx["utm_medium"]) or "(sem conjunto)"
        rows.append({
            "row": row, "prod": prod, "kind": product_kind(prod),
            "d": parse_date(cell(row, sidx["created"])),
            "email": norm(cell(row, sidx["email"])),
            "camp": camp, "adset": adset, "ad": ad,
            "meta": 1 if meta_hit is not None else 0,
            # Alerta: venda com UTM de campanha do funil que não acha gasto na
            # planilha do Meta (anúncio ausente / campanha ausente).
            "miss": miss or (None if meta_hit is not None or not ck.startswith(SIGLA_KEY)
                             else "campanha"),
        })

    # Vínculo por e-mail: cada comprador -> compras FRONT dele (com a atribuição).
    fronts_by_email = {}
    if LINK_BY_EMAIL:
        for r in rows:
            if r["kind"] == "front" and r["email"]:
                fronts_by_email.setdefault(r["email"], []).append(r)

    def front_of(r):
        """Compra front do mesmo e-mail que melhor explica a venda pós-front:
        prefere a atribuída ao Meta e a mais recente até a data da venda."""
        # Só fronts comprados ATÉ a data da venda: um front posterior não pode ter
        # gerado a venda (antes, uma ascensão de set/2026 herdava um front de dez/2026).
        d = r["d"] or "9999-99-99"
        cands = [f for f in (fronts_by_email.get(r["email"]) or []) if (f["d"] or "") <= d]
        if not cands:
            return None
        return max(cands, key=lambda f: (f["meta"], f["d"] or ""))

    def same_day_front(r):
        """Front do mesmo e-mail no MESMO dia (mesma sessão de compra: upsell e
        downsell one-click saem do checkout do front)."""
        fs = [f for f in (fronts_by_email.get(r["email"]) or []) if f["d"] and f["d"] == r["d"]]
        return max(fs, key=lambda f: f["meta"]) if fs else None

    sales = []
    for r in rows:
        kind = r["kind"]
        main = kind == "front"
        camp, adset, ad, mt = r["camp"], r["adset"], r["ad"], r["meta"]
        linked = 0
        # Mesma sessão: upsell/downsell/ascensão no mesmo dia de um front do mesmo
        # comprador seguem a atribuição do FRONT, mesmo com UTM própria. A Hotmart às
        # vezes grava o front como orgânico (link_in_bio) e o upsell com a UTM do
        # anúncio — o anúncio ficava com upsell sem front (ex. AD_099, 29/12/2026).
        if not main and LINK_BY_EMAIL:
            f = same_day_front(r)
            if f is not None and (f["camp"], f["ad"], f["meta"]) != (camp, ad, mt):
                camp, adset, ad, mt = f["camp"], f["adset"], f["ad"], f["meta"]
                linked = 1
        if not main and not mt and not linked:
            f = front_of(r)
            if f is not None:
                # Herda a atribuição da compra front do mesmo comprador.
                camp, adset, ad, mt = f["camp"], f["adset"], f["ad"], f["meta"]
                linked = 1
        # Visão Geral = TUDO: toda venda paga dos produtos do funil (front,
        # upsell, downsell, ascensão), rastreada ou não. Produtos fora do funil
        # (kind "other") só entram se casarem com um anúncio do Meta.
        # A aba Meta Ads filtra depois por meta=1 (UTM própria ou front do
        # mesmo e-mail atribuído ao Meta).
        if kind == "other" and not (r["meta"] or linked):
            continue
        row = r["row"]
        sales.append({
            "d": r["d"],
            "camp": camp, "adset": adset, "ad": ad,
            "prod": r["prod"] or "—",
            "k": kind,
            # Valor exatamente como cai na planilha (parcelas do parcelamento
            # inteligente da Hotmart entram pelo valor da parcela).
            "val": round(to_float(cell(row, sidx["val"])), 2),
            "main": 1 if main else 0,
            # meta=1: venda (ou o front do mesmo comprador) casa com
            # campanha+anúncio real do Meta (tráfego pago).
            "meta": mt,
            "lk": linked,
            "nm": first_last_initial(cell(row, sidx["name"])),
            "em": mask_email(cell(row, sidx["email"])),
            "loc": loc_from_phone(cell(row, sidx["phone"])),
        })

    dates = sorted({d for d in ([m["d"] for m in meta if m["d"]] + [s["d"] for s in sales if s["d"]])})
    now_brt = datetime.now(BRT)
    alertas = build_alertas(rows, manual_used, now_brt) + day_override
    return {
        "build": {
            "generated_at_brt": now_brt.strftime("%d/%m/%Y %H:%M"),
            "build_id": datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
            "today": now_brt.strftime("%Y-%m-%d"),
            "date_min": dates[0] if dates else None,
            "date_max": dates[-1] if dates else None,
            "tax_factor": TAX_FACTOR,
            "client_name": CLIENT_NAME,
            "client_sub": CLIENT_SUB,
            "tax_label": TAX_LABEL,
            "main_product": MAIN_PRODUCT,
            "main_product_prefix": MAIN_PRODUCT_PREFIX,
            "ia_worker_url": IA_WORKER_URL,
            # Metas da aba Relatórios (código de cor de CAC/ROAS)
            "cac_target": CAC_TARGET,
            "roas_target": ROAS_TARGET,
            "report_band_low": REPORT_BAND_LOW,
            "report_band_high": REPORT_BAND_HIGH,
        },
        "meta": meta,
        "sales": sales,
        "ad_links": ad_links,
        # Dados faltando na planilha do Meta (vendas sem gasto) + gasto manual ativo.
        "alertas": alertas,
        # Briefings do Gestor por período (gerados por IA 1x/dia via Routine e
        # salvos em build/relatorios.json). Preenchido em process()/main via
        # load_briefings(); fica {} se o arquivo não existir.
        "briefings": {},
    }


# --------------------------------------------------------------------------- #
# Briefings do Gestor (aba Relatórios) — texto gerado por IA 1x/dia
# --------------------------------------------------------------------------- #
def load_briefings(path: str) -> dict:
    """Lê build/relatorios.json (gerado pela Routine diária). Estrutura:
        {"generated_at": "...", "periodos": {"<preset>": {...}, ...}}
    Retorna o dict de períodos (ou {} se o arquivo não existir/for inválido).
    A geração NÃO acontece aqui — este build só lê o texto já pronto, sem
    chamar nenhuma API (custo zero no build/no navegador)."""
    if not path or not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            obj = json.load(f)
        return obj if isinstance(obj, dict) else {}
    except (ValueError, OSError):
        return {}


# --------------------------------------------------------------------------- #
# Render
# --------------------------------------------------------------------------- #
def render(data, template_path):
    # A dashboard é montada a partir de arquivos separados (visual x lógica):
    #   template.html          -> esqueleto HTML (com placeholders __STYLES__/__APP_JS__)
    #   identidade-visual.css  -> TODAS as cores (edite aqui p/ mexer só em cor)
    #   estilos.css            -> layout/componentes
    #   app.js                 -> lógica + renderização
    # Esta função só COSTURA os arquivos e injeta os dados; não altera nada deles.
    base = os.path.dirname(os.path.abspath(template_path))
    def readf(name):
        with open(os.path.join(base, name), "r", encoding="utf-8") as f:
            return f.read()
    with open(template_path, "r", encoding="utf-8") as f:
        tpl = f.read()
    styles = readf("identidade-visual.css") + "\n" + readf("estilos.css")
    tpl = tpl.replace("__STYLES__", styles)
    tpl = tpl.replace("__APP_JS__", readf("app.js"))
    tpl = tpl.replace("__DATA_JSON__", json.dumps(data, ensure_ascii=False))
    tpl = tpl.replace("__BUILD_ID__", data["build"]["build_id"])
    tpl = tpl.replace("__GENERATED_BRT__", data["build"]["generated_at_brt"])
    return tpl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta-file")
    ap.add_argument("--sales-file")
    ap.add_argument("--template", default="build/template.html")
    ap.add_argument("--out", default="dist/index.html")
    args = ap.parse_args()

    meta_rows = load_meta_rows(args.meta_file)
    sales_rows = load_rows(SALES_CSV_URL, args.sales_file)
    data = process(meta_rows, sales_rows)

    # Briefings do Gestor (texto por IA, gerado 1x/dia pela Routine) — lidos do
    # arquivo versionado ao lado do template. Sem chamada de API no build.
    briefings_path = os.path.join(os.path.dirname(os.path.abspath(args.template)), "relatorios.json")
    data["briefings"] = load_briefings(briefings_path)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render(data, args.template))

    b = data["build"]
    vendas = sum(s["main"] for s in data["sales"])
    fat = sum(s["val"] for s in data["sales"])
    print("== build ok ==", file=sys.stderr)
    print(f"  periodo : {b['date_min']} -> {b['date_max']}", file=sys.stderr)
    print(f"  meta    : {len(data['meta'])} linhas", file=sys.stderr)
    print(f"  sales   : {len(data['sales'])} linhas (funil) · Vendas(principal): {vendas} · Fat: R$ {fat:,.2f}", file=sys.stderr)
    kinds = {}
    for s in data["sales"]:
        kinds[s["k"]] = kinds.get(s["k"], 0) + 1
    print(f"  produtos: {kinds} · vinculadas por e-mail: {sum(s['lk'] for s in data['sales'])}", file=sys.stderr)
    print(f"  out     : {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
