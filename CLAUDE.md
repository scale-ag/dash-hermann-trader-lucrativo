# CLAUDE.md — Dashboard de Controle de Tráfego Pago (TEMPLATE)

> Este arquivo é lido automaticamente pelo Claude Code ao abrir o repositório.
> Configurado para o cliente **Hermann Greb**
> (funil "Desafio Trader Lucrativo", sigla `DTL`).
> A engine (`build/template.html`, `build/build.py`, `build/app.js`, CSS,
> `ia-worker/worker.js`, workflows) é genérica e não deve ser editada por
> cliente; os valores do cliente ficam em **`build/config.py`** (config do funil)
> e **`config.js`** (metadados de publicação no GitHub). Veja também `README.md`.

---

## ✅ CHECKLIST DE NOVO CLIENTE

Ordem para colocar um cliente novo no ar. Todo valor específico do cliente está
marcado como `<<PREENCHER: descrição>>` — ao final, este comando **não pode
retornar nada** (exceto este checklist e o guard em `build/build.py`):

```bash
grep -rn "<<PREENCHER" --exclude-dir=.git . | grep -v -E "^\./(CLAUDE|AGENTS)\.md:|build/build\.py:|build/config\.example\.py:"
```

1. [ ] **Criar o repositório do cliente** a partir deste template ("Use this
   template" no GitHub) e habilitar o Actions nele.
2. [ ] **`build/config.py` — planilha(s)** (o build se recusa a rodar enquanto
   houver marcador de texto aqui):
   - `SPREADSHEET_ID` — ID da planilha do Meta Ads
   - `SPREADSHEET_ID_SALES` — só se Compradores estiver em outra planilha (senão `""`)
   - `GID_META`, `GID_SALES` — gid de cada aba
   - Planilha(s) com "Qualquer pessoa com o link pode visualizar".
3. [ ] **`build/config.py` — regras de negócio:**
   - `TAX_FACTOR` (imposto do Meta; `1.0` se não houver)
   - `MAIN_PRODUCT_PREFIX` (prefixo do produto principal, sem acento/minúsculas)
   - `AD_UTM_COLUMN` — qual coluna UTM carrega o `Ad Name` do Meta
     (`utm_content`/`utm_term`/`utm_medium`). **Confira nos dados**: casar pela
     coluna errada zera as atribuições (ver "Problemas conhecidos" #10).
   - `COUNT_ALL_AS_PAID` (`True` se toda linha é venda paga)
4. [ ] **`build/config.py` — rótulos:** `CLIENT_NAME`, `CLIENT_SUB`, `TAX_LABEL`, `MAIN_PRODUCT`.
5. [ ] **`build/config.py` — metas da aba Relatórios:** `CAC_TARGET`, `ROAS_TARGET`
   (e, se quiser, `REPORT_BAND_LOW`/`REPORT_BAND_HIGH`).
6. [ ] **Teste local** com CSVs exportados das abas (não commitar os CSVs):
   `python build/build.py --meta-file meta.csv --sales-file sales.csv --out dist/index.html`
   — conferir as 4 abas, tema claro/escuro, filtros e se a aba Meta Ads mostra vendas.
7. [ ] **`config.js`** — `GITHUB_USERNAME`, `GITHUB_REPOSITORY`, `PROJECT_NAME`.
8. [ ] **`CLAUDE.md`** (seção "Fontes de dados" e "Convenções de campanha") —
   URL pública, cliente/funil, sigla, tabela de planilhas/gids/abas, colunas
   reais, pontos de atenção, convenção de nomes de campanha/conjunto/anúncio.
9. [ ] **`AGENTS.md`** — URL pública e cliente/funil no bloco "Projeto".
10. [ ] **`README.md`** — título, cliente/funil, produto principal, URL pública do Pages.
11. [ ] **`SETUP-CRON.md`** — owner/repo e URL do Pages; gerar um **token
    fine-grained novo** (só esse repo, Actions: Read and write) e cadastrá-lo
    **apenas no cron-job.org** (nunca commitar o token).
12. [ ] **GitHub Pages** — Settings → Pages → Source: **GitHub Actions**; rodar
    "Build & Deploy Dashboard" uma vez na `main`.
13. [ ] **Worker da IA Insights** (`SETUP-IA.md`) — criar o Worker na Cloudflare
    e colocar o mesmo nome em `ia-worker/wrangler.toml` (`name`).
14. [ ] **4 Secrets do repositório** (Settings → Secrets and variables → Actions):
    `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, `ANTHROPIC_API_KEY`,
    `INSIGHTS_PASSWORD` — valores só no GitHub, nunca em arquivo do repo.
15. [ ] **Deploy do Worker** — commit tocando `ia-worker/` (ou rodar
    `deploy-worker.yml` manualmente); conferir que o KV foi criado.
16. [ ] **`build/config.py` → `IA_WORKER_URL`** com a URL do Worker; novo build.
17. [ ] **Aba Relatórios** — rodar `gerar-relatorios-metrics.yml` uma vez e
    configurar a Routine diária dos briefings (`build/GUIA-RELATORIOS.md`).
18. [ ] **Testar** — Gerar insights na aba IA Insights e recarregar em outro navegador.
19. [ ] **Rodar o `grep` do topo** e confirmar que não sobrou nenhum marcador.

---

## O que é

Dashboard de **Controle de Tráfego Pago** — app de BI estático (HTML/CSS/JS + Chart.js
via CDN) publicado no **GitHub Pages**, que cruza o gerenciador **Meta Ads** com a lista
de **Compradores** e se atualiza a cada ~30 min (build na nuvem via GitHub Actions,
disparado pelo cron-job.org). **Somente leitura** das planilhas.

- **URL pública:** `https://scale-ag.github.io/dash-hermann-trader-lucrativo/`
- **Cliente/projeto:** Hermann Greb — Desafio Trader Lucrativo (subtítulo "Funil VSL")
  (rótulos exibidos vêm de `CLIENT_NAME`/`CLIENT_SUB` em `build/config.py`)
- **Tipo de funil:** venda direta VSL (o "lead" já é a compra do front) —
  `Anúncio → Página → VSL → Checkout → Compra (front) → Upsell/Downsell → Ascensão`

## Fontes de dados (Google Sheets)

Leitura via export CSV, **somente leitura** (nunca modificar as planilhas).
Meta Ads e Compradores ficam em **planilhas separadas**.

| Fonte | Planilha (`SPREADSHEET_ID*`) | gid | Aba |
|-------|------------------------------|-----|-----|
| **Meta Ads** (de 26/11/2026 em diante) | `1F8J_omHS6dB7mmW6uFBpDSNR1Mg4ba5V-5VYlcnRMc4` | `0` | QUERIES DTL \| META |
| **Meta Ads** (antes de 26/11/2026) | `1F8J_omHS6dB7mmW6uFBpDSNR1Mg4ba5V-5VYlcnRMc4` | `1051924679` | QUERIES DTL RETROATIVO |
| **Compradores** | `1_Er3ILbAY4ntIWL6Dxw_bvqDSqDfl36yAquz_RkbBOE` | `1313255428` | hotmart (**só esta aba**) |

**Colunas reais — Meta Ads** (o `header_index` do `build.py` casa por nome, a
ordem não importa):
Day · Campaign Name · Ad Set Name · Ad Name · Amount Spent · Impressions · Link Clicks · Landing Page Views · Checkouts Initiated · Reach

**Colunas reais — Compradores (hotmart):**
Data · Produto · Nome · Telefone · Email · UTM Source · UTM Medium · UTM Campaign · UTM Content · Status · Faturamento · SCK · SRC · Source · Campaign · Medium · content
— receita = **Faturamento** (`R$ 1.490,71`), valor da linha como cai na planilha.

### Pontos de atenção deste cliente (verificado em 11/12/2026)

- **Meta Ads em 2 abas, sem sobreposição** (`META_SOURCES` em `build/config.py`, desde
  15/12/2026): da aba *QUERIES DTL | META* só entram datas **≥ 26/11/2026**; da
  *QUERIES DTL RETROATIVO* só datas **≤ 25/11/2026** (as duas trazem dias repetidos,
  o filtro por data evita contar gasto 2×). A planilha nova está com download
  desativado para leitores — o `/export` cai no login do Google e o build lê pelo
  endpoint `gviz` (fallback automático em `fetch_csv`).

- **Datas** de Compradores em `DD-MM-AAAA HH:MM` — o build usa só a data (hora ignorada).
- **Status:** só conta **`APPROVED`** (`PAID_STATUSES`). A Hotmart grava a mesma venda
  2× — uma linha `APPROVED` e, depois da garantia, outra `COMPLETED`; contar as duas
  duplicaria as vendas.
  Decisão do cliente (14/12/2026): manter **só APPROVED** mesmo para as ~74 vendas que
  aparecem apenas como `COMPLETED` (sem linha APPROVED) — elas ficam fora da contagem.
- **UTM Campaign truncado pela Hotmart** (nomes longos chegam cortados em 71/75/79…
  caracteres) e às vezes com `+` no lugar de espaço (`DTL+ | +E4-VEN+`): o build trata
  `+` como espaço e, sem par exato, aceita a **única** campanha do Meta que começa com o
  UTM recebido (mín. 20 caracteres) + anúncio exato (`mkey`/`MIN_TRUNC_CAMP` em `build.py`).
- **UTM Content também chega cortado** em nomes de anúncio longos (ex. AD_103/AD_106 da CP24):
  sem par exato, o build aceita o **único** anúncio da campanha que começa com o UTM (mín. 20
  caracteres, `MIN_TRUNC_AD`) e usa o Ad Name completo do Meta (desde 28/12/2026).
- **Anúncio/conjunto ausente da planilha do Meta** (ex. AD_061 da CP13, conjunto
  `... | AD061 - CP13`, 19–23/12/2026): se a campanha existe no Meta e o anúncio não, a venda
  conta na campanha real. O gasto entra corrigindo a consulta da planilha ou, enquanto isso,
  por **`META_MANUAL_ROWS`** em `build/config.py` (gasto diário sem imposto, lançado à mão; só
  vale enquanto a planilha não tiver NENHUMA linha do par campanha+anúncio, então nunca conta 2×).
  Em uso: AD_061 da CP13 = R$ 6.889,31 (total do Gerenciador, informado em 28/12/2026, dividido
  por igual entre 19 e 23/12 — trocar pelos valores diários reais se vierem).
- **Gasto de um dia lançado à mão** (`META_DAY_OVERRIDE` em `build/config.py`): quando a
  planilha do Meta trava no meio do dia, o gasto daquele dia (por CP + nº do anúncio, sem
  imposto, tirado do Gerenciador) substitui o da planilha; anúncio da planilha fora da lista
  fica com 0. Só vale enquanto o total da planilha no dia for menor que o informado.
  Usado em 29/12/2026 (planilha travada em R$ 734,87; Gerenciador R$ 3.422,62) e retirado
  no mesmo dia, quando a planilha voltou (R$ 3.880,59, todos os anúncios ≥ Gerenciador).
  Hoje está vazio.
- **Alarme de dados do Meta** (desde 28/12/2026): o build lista em `alertas` as vendas dos
  últimos `ALERT_DAYS` (21) dias com UTM do funil (`DTL…`) que não acham gasto na planilha
  (anúncio ou campanha ausente) e o gasto manual em uso. Aparece como botão vermelho na topbar
  ("⚠ N vendas sem gasto no Meta") e como `::warning` no log do Actions. Botão vermelho =
  corrigir a consulta da planilha.
- A aba do Meta depende do intervalo de datas da consulta que a alimenta: em 14/12/2026
  ela passou a trazer só desde 11/12 (antes, desde 24/11) — gasto fora desse intervalo
  some da dashboard. Ajustar na consulta da planilha, não no código.
- **Ad Name** vem em `UTM Content` (237 valores batem com o Meta; demais colunas 0);
  `UTM Campaign` = Campaign Name. As colunas `Source/Campaign/Medium/content` são de um
  rastreio antigo (sigla `DTB`, jun–jul/2026) e **não** são usadas.
- **Ascensão em parcelas** (parcelamento inteligente Hotmart): linhas de R$ 24,75 /
  R$ 124,75 entram **como caem na planilha** (cada linha conta, pelo valor da parcela).
- Aba Meta começa em 24/11/2026; Compradores tem histórico desde 2026 (+1 linha de teste de 2017).
- Abas que **NÃO** devem ser usadas: `BM1`, `BM2` (Meta) e `Db`, `2aca465`, `F35qra8C`,
  `Cópia de hotmart` (Compradores).

### Critério de MQL

Funil VSL de venda direta — não há etapa de MQL nesta dashboard.

URL de export CSV: `https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export?format=csv&gid={GID}`

### Métricas do funil (`build.py` + `app.js`) — todas as tabelas
Gasto · CPM · CPC · CTR · Custo por Visualização de Página · Connect Rate (Vis. Página/Cliques) ·
Checkouts Iniciados · Custo por Checkout · Taxa de Checkout (Checkouts/Vis. Página) ·
Compras Front · CAC · Taxa de Compra (Compras/Checkouts) · Conv. LP (Compras/Vis. Página) ·
ROAS Front · Upsell · Taxa Upsell (Upsell/Front) · Downsell · Taxa Downsell (Downsell/Front) ·
ROAS Funil (front+upsell+downsell) · Ascensão · Taxa Ascensão (Ascensão/Front) ·
Faturamento · ROAS Total (com ascensão).

> A engine (`build.py`, `app.js`, `template.html`, `estilos.css`) foi **estendida para
> este cliente** (datas DD-MM-AAAA, `PAID_STATUSES`, papéis de produto
> up/down/asc, vínculo por e-mail e as métricas acima). Os novos campos de
> `config.py` são opcionais — sem eles a engine se comporta como o template.

### Produto principal / atribuição
- **Front** = `MAIN_PRODUCT_PREFIX = "trader lucrativo"` → *Trader Lucrativo - Método Hermann Greb* (R$ 297).
  Base de **Compras Front / CAC / Taxa de Compra / Ticket**.
- **Upsell** = *DNA Expert 6 meses* (`UPSELL_PREFIX`) · **Downsell** = *DNA Expert 3 meses*
  (`DOWNSELL_PREFIX`) · **Ascensão** = *Sala Educacional DNA do Trader* (`ASCENSAO_PREFIX`).
- Uma venda casa com o Meta pelo par **`UTM Campaign` + `UTM Content`** (campanha + anúncio)
  e herda campanha/conjunto **reais do Meta** (`meta=1`).
- **Vínculo por e-mail** (`LINK_BY_EMAIL`): upsell/downsell/ascensão sem UTM própria herdam
  a campanha/conjunto/anúncio da compra **front do mesmo e-mail** (prefere a atribuída ao
  Meta e a mais recente até a data da venda). Produto pós-front de quem não comprou o
  front e não tem UTM do Meta fica fora do funil.
- Só conta status `APPROVED`.
- **Mesma sessão manda** (desde 30/12/2026): upsell/downsell/ascensão comprados no **mesmo
  dia** de um front do mesmo e-mail seguem a atribuição do **front**, mesmo com UTM própria. A
  Hotmart às vezes grava o front como orgânico (`ig / social / link_in_bio`) e o upsell, na
  mesma sessão (mesmo `SRC`), com a UTM do anúncio — o anúncio ficava com upsell sem front
  (ex. AD_099 da CP26 em 29/12; 8 casos entre nov e dez/2026).
- O vínculo por e-mail só usa fronts comprados **até** a data da venda (antes, 2 ascensões de
  set–out/2026 herdavam fronts de dez/2026).
- Ascensão em criativo sem venda no dia **não é erro**: a ascensão é vendida em média ~6 dias
  depois do front (até 28) e entra na data em que foi paga, no criativo que trouxe o comprador.
- Linhas de set–nov/2026 com UTM no formato antigo (`s=Meta-Ads`, `m=AUTO`, campanha cortada)
  não casam com o Meta; afeta só o histórico, não dezembro.

### Imposto Meta Ads
Toggle ON aplica o `TAX_FACTOR` (definido em `build/config.py`) sobre os custos do Meta.

### Convenções de campanha
- **Sigla do funil: `DTL`** (única sigla no Campaign Name da aba Meta).
- Nomenclatura de campanha: `SIGLA | ETAPA | TEMPERATURA | OBJETIVO | ABO/CBO | AAAA-MM-DD | DESCRIÇÃO`
  (ex.: `DTL | E6-VEN | P2-FRIO | CONV | ABO | 2026-10-18 | Teste de Ads`)
- Nomenclatura de conjunto: `AUTO | PÚBLICO | CRIATIVO` (ex.: `AUTO | PFRIO | IMG_7640`, `AUTO | PQUENTE`)
- Nomenclatura de anúncio: nome do arquivo do criativo (ex.: `V3_2026-12-08_do-grito-ao-celular_v2.mp4`, `AD018_trader_Lucrativo`)
- Mapeamento UTM → Meta neste cliente (verificado nos dados):
  `UTM Campaign → Campaign Name` · `UTM Medium → Ad Set Name` · `UTM Content → Ad Name`.

O match com o Meta (campo `meta`, usado pela aba Meta Ads) exige `utm_campaign` +
a coluna de `AD_UTM_COLUMN` batendo com uma linha real do Meta; quando casa, a venda
herda a campanha/conjunto reais do Meta (para o gasto e a venda caírem na mesma linha
das tabelas).
## IA Insights

Aba de análise por IA (Claude) do funil e das estruturas ativas — ver `SETUP-IA.md`
para o passo a passo completo de configuração do backend (Cloudflare Worker +
deploy automático via GitHub Actions).

**Persistência:** o último resultado gerado fica salvo no **Worker (KV namespace
`INSIGHTS_KV`)**, não no navegador — por isso qualquer visitante, em qualquer
navegador, vê os mesmos insights sem precisar gerar de novo. A URL do Worker vem
embutida no build (`IA_WORKER_URL` em `build/config.py`); a senha (`INSIGHTS_PASSWORD`)
só é exigida para **gerar** novos insights (POST), não para ler os já gerados
(GET, público). O workflow `deploy-worker.yml` cria o KV namespace sozinho no
primeiro deploy; se o `CLOUDFLARE_API_TOKEN` não tiver a permissão "Workers KV
Storage: Edit", ele publica o Worker sem persistência (volta ao comportamento
antigo, sem quebrar o deploy) e avisa no log do Actions.

## Arquitetura / arquivos

A dashboard é montada a partir de **arquivos separados** (visual x lógica), costurados
pelo `build.py` no `render()` — assim dá para mexer só em cor/layout sem tocar na lógica:

```
build/build.py             # ENGINE: lê os 2 CSVs (read-only), emite meta[]/sales[] e COSTURA os arquivos abaixo
build/config.py            # CONFIG DO CLIENTE (troque os marcadores <<PREENCHER>>)
build/config.example.py    # modelo comentado de build/config.py
build/template.html        # esqueleto HTML (placeholders __STYLES__ / __APP_JS__ / __DATA_JSON__)
build/identidade-visual.css # ⭐ TODAS as cores (temas claro/escuro, paleta de gráficos, heatmap). Edite AQUI p/ mexer só em cor.
build/estilos.css          # layout/componentes (CSS não-cor)
build/app.js               # lógica + renderização (gráficos/heatmap leem as cores via CSS vars)
.github/workflows/deploy.yml         # roda build.py e publica no Pages
.github/workflows/deploy-worker.yml  # publica o Worker da IA Insights (Cloudflare)
.github/workflows/gerar-relatorios-metrics.yml # 23:50 BRT: busca as planilhas e commita relatorios_metrics.json
ia-worker/worker.js    # backend da aba IA Insights (ENGINE — não editar por cliente)
ia-worker/wrangler.toml # nome do Worker (marcador <<PREENCHER>> no campo name)
build/relatorios.json  # briefings do Gestor por período (aba Relatórios) — VERSIONADO (criado pela Routine; não vem no template)
build/relatorios_metrics.json # números por período (gerado pelo Actions, lido pela Routine) — VERSIONADO (criado pelo Actions; não vem no template)
build/gerar_relatorios.py # calcula as métricas por período (rodado pelo Actions, não pela Routine)
build/GUIA-RELATORIOS.md  # passo a passo da Routine que regenera os briefings
dist/index.html        # saída gerada (gitignored; o Actions reconstrói)
GUIA-REPLICACAO.md     # engine explicada + solução dos problemas de publicação
config.js               # metadados de publicação (GitHub) — marcadores <<PREENCHER>>
config.example.js       # cópia vazia de config.js, para referência
AGENTS.md               # checklist + resumo para outros agentes (Codex etc.)
SETUP-CRON.md          # valores do cron-job.org (owner/repo com marcadores)
SETUP-IA.md            # passo a passo da aba IA Insights
```

### Aba Relatórios (relatórios automáticos do funil)
Aba entre **Meta Ads** e **IA Insights**. Reaproveita os filtros de data da topbar
e os dados já embutidos (`meta[]`/`sales[]`) — tudo calculado no navegador (custo
zero): cards **Visão Geral Total** (todas as vendas) e **Tráfego** (só Meta Ads),
tabela diária resumida (Total | Ads), visão por campanha, **Top 5 / Piores 5
anúncios** (com link do criativo via coluna *Creative Instagram Permalink* →
`ad_links`, se a planilha do cliente tiver essa coluna). **Código de cor**
(vermelho/amarelo/verde/ciano) só em **CAC** e **ROAS**, conforme
`CAC_TARGET`/`ROAS_TARGET` em `build/config.py` (desempenho = ROAS `valor/meta`,
CAC `meta/valor`).

O **Briefing do Gestor** (texto interpretativo por período) é **pré-gerado por IA**
e lido de `build/relatorios.json` — **sem chamada de API no navegador nem créditos
da Anthropic**. Regeneração em **2 etapas diárias** (o sandbox do agente não alcança
o Google Sheets, só o runner do GitHub Actions — ver "problemas conhecidos" #4):
**23:50 BRT** o workflow `gerar-relatorios-metrics.yml` busca as planilhas e commita
`build/relatorios_metrics.json` (só números); **23:59 BRT** uma **Routine do
Claude Code** lê esse arquivo, migra o texto que estava em "hoje" para "ontem" e
redige os 9 briefings do zero seguindo `build/GUIA-RELATORIOS.md`, commitando
`relatorios.json`. Rodar no fim do dia (não de manhã) garante que "hoje" seja
analisado com o dia quase completo. Se o JSON não existir, a aba mostra tudo
menos o briefing (cards/tabelas seguem funcionando). Configure essa Routine (ou
equivalente) por cliente — não vem pronta neste template.

O `build.py` **não agrega**: exporta as linhas cruas e toda a lógica (filtros, KPIs,
tabelas, gráficos, heatmap, imposto, tema) roda no navegador.

Teste local:
`python build/build.py --meta-file meta.csv --sales-file sales.csv --out dist/index.html`

## Publicação — problemas conhecidos e soluções

1. **Push com integração somente‑leitura:** se `git push`/MCP derem `403 Resource not
   accessible by integration`, faça push com o **PAT do usuário** direto ao github.com
   (`git push https://x-access-token:<TOKEN>@github.com/<owner>/<repo>.git main:main`).
   **Nunca** grave o token no `.git/config` (use a URL efêmera).
2. **cron-job.org só funciona na `main`:** `workflow_dispatch` só existe na branch padrão.
3. **Pages liga sozinho:** `actions/configure-pages@v5` com `enablement: true`
   (+ `permissions: {pages: write, id-token: write}`).
4. **Proxy do sandbox:** o agente NÃO alcança `docs.google.com`, `*.github.io` nem a API
   REST de Actions/Pages e nem `api.cloudflare.com` — mas o runner do Actions alcança
   tudo. Teste dados com CSV local; deploys da Cloudflare passam pelo GitHub Actions.
5. **Token exposto no chat:** revogar e gerar um novo (fine‑grained, só Actions: r/w no repo).
6. **"Senha incorreta" na aba IA Insights após um deploy:** normalmente indica que os
   secrets `ANTHROPIC_API_KEY`/`INSIGHTS_PASSWORD` não estão cadastrados como Secrets
   do repositório no GitHub — o workflow `deploy-worker.yml` os reaplica no Worker a
   cada deploy; sem eles cadastrados, o Worker fica sem senha válida.
7. **Insights "somem":** se estiverem salvos só no navegador (versões antigas do
   template), limpar dados do navegador apaga tudo. A partir desta versão a
   persistência é no Worker (KV) — ver seção "IA Insights" acima; confirme que
   `IA_WORKER_URL` está preenchido em `build/config.py` e que o log do deploy do Worker
   não mostrou o aviso de KV sem permissão.
9. **"A dash trava" / "não atualiza":** o build roda a cada 30 min e publica normalmente
   — confira em Actions antes de suspeitar do pipeline. Duas causas reais, ambas já
   corrigidas em `build/app.js`:
   - *Travar*: a versão antiga fazia `location.href=...` a cada 30 min, recarregando a
     página por cima do usuário. Filtros, seleção de campanha/anúncio e rolagem eram
     perdidos no meio da análise (parece travamento) e cada recarga empilhava uma
     entrada no histórico. Agora a página **não recarrega sozinha**: ela consulta a
     versão publicada e mostra um aviso "Novos dados publicados · Atualizar agora".
   - *Não atualizar*: as metatags `http-equiv="Cache-Control"` do `<head>` **não
     controlam o cache HTTP** — quem decide são os cabeçalhos da resposta, e no GitHub
     Pages não dá para defini-los. Abrir a URL "pelada" podia entregar uma cópia de
     cache mesmo com build novo publicado. O checador resolve isso comparando
     `<meta name="build">` (buscado com `cache:'no-store'`) com o `build_id` carregado.
   Para conferir qual build está na tela: rodapé do menu lateral (`build ...`) e
   "Última atualização" na topbar.
10. **Venda não aparece na aba Meta Ads (ou aparece na campanha errada):** confirme
   qual coluna UTM da planilha do cliente carrega o identificador real do anúncio do
   Meta (`Ad Name`) e ajuste `AD_UTM_COLUMN` em `build/config.py`. **Não assuma pela
   convenção** — há clientes em que é `utm_term` e o `utm_content` traz o
   posicionamento (`Instagram_Feed`/`Stories`); em outros é o contrário. Jeito rápido
   de decidir: contar, para cada coluna UTM, quantos valores batem exatamente com o
   conjunto de `Ad Name` do Meta — a coluna certa bate quase 100%, as outras batem 0.
   Casar pela coluna errada zera as atribuições. Além disso, nomes de anúncio podem se
   repetir entre campanhas diferentes — o match precisa ser **campanha+anúncio juntos**
   (`utm_campaign` + coluna de `AD_UTM_COLUMN`), senão a venda pode ser atribuída à campanha errada.
   Confira o valor real do `Ad Name` na API/painel do Meta e compare com as colunas
   UTM antes de mexer no alias.
