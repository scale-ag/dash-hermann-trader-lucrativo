# Prompt completo para recriar a Dashboard de Tráfego Pago (Funil VSL)

Este arquivo descreve a dashboard **inteira**, do jeito que ela está hoje (versão de
29/12/2026 do cliente Hermann Greb · Desafio Trader Lucrativo). Serve para recriá-la
para outro cliente ou funil, a partir deste repositório ou do zero.

## Como usar

1. Crie o repositório novo:
   - **Opção A (recomendada):** a partir deste repositório (`scale-ag/dash-hermann-trader-lucrativo`).
     Use **Use this template** se ele estiver marcado como template, ou **Import repository**
     no GitHub. O código já vem pronto e o Claude só troca dados e textos.
   - **Opção B:** repositório vazio. O Claude constrói tudo seguindo a especificação abaixo.
2. Abra uma sessão do Claude Code com o repositório novo como origem.
3. Copie o prompt abaixo e troque **todo trecho entre colchetes `[ALTERAR: ...]`**.
   Trechos sem colchetes podem ficar como estão.

---

## PROMPT (copie a partir daqui)

```
Criar uma dashboard de controle de tráfego pago (funil VSL de venda direta),
igual à dashboard scale-ag/dash-hermann-trader-lucrativo na versão final.

O repositório novo já foi criado por mim e é a origem desta sessão
(owner/repo = o do git remote). [ALTERAR: escreva "Ele foi criado a partir da
dash do Hermann e já tem o código" OU "Ele está vazio: construa tudo do zero"]

Antes de editar qualquer coisa: rode grep -rn "PREENCHER" ., me mostre as
colunas das planilhas, o plano e ESPERE minha aprovação.

======================================================================
1. DADOS DO FUNIL
======================================================================
* Nome do funil:            [ALTERAR: nome do funil, ex. Desafio Trader Lucrativo]
* Nome do cliente/projeto:  [ALTERAR: nome do cliente, ex. Hermann Greb]
* Subtítulo:                [ALTERAR: subtítulo exibido, ex. Funil VSL]
* Sigla do funil:           [ALTERAR: sigla que abre o Campaign Name, ex. DTL — ou
                             "descubra pelo Campaign Name" e me pergunte se houver mais de uma]

======================================================================
2. FONTES DE DADOS (somente leitura, NUNCA modificar as planilhas)
======================================================================
(Preenchido com as planilhas atuais do Hermann. Para outro cliente, troque os
links, abas, gids e datas.)
* Meta Ads — planilha: https://docs.google.com/spreadsheets/d/1F8J_omHS6dB7mmW6uFBpDSNR1Mg4ba5V-5VYlcnRMc4/edit
  (ID 1F8J_omHS6dB7mmW6uFBpDSNR1Mg4ba5V-5VYlcnRMc4)
  - Aba atual:      "QUERIES DTL | META" (gid 0)
    a partir de:    2026-11-26
  - Aba retroativa: "QUERIES DTL RETROATIVO" (gid 1051924679)
    até:            2026-11-25
  - As duas abas NÃO podem se sobrepor: cada uma só entra no seu intervalo de
    datas, para não contar o mesmo dia 2x.
  - Esta planilha está com download desativado para leitores: o /export cai no
    login do Google, então leia pelo endpoint gviz (seção 5).
  - Contas de anúncio do funil: CA01 e CA04 (a CA04 pode estar pausada; sem
    linhas dela não é erro)
* Compradores (Hotmart) — planilha: https://docs.google.com/spreadsheets/d/1_Er3ILbAY4ntIWL6Dxw_bvqDSqDfl36yAquz_RkbBOE/edit
  (ID 1_Er3ILbAY4ntIWL6Dxw_bvqDSqDfl36yAquz_RkbBOE)
  - Aba a usar: "hotmart" (gid 1313255428) — só esta aba
* Abas que NÃO devem ser usadas: BM1 e BM2 (planilha do Meta); Db, 2aca465,
  F35qra8C e "Cópia de hotmart" (planilha de compradores)
* Na aba hotmart, as colunas Source, Campaign, Medium e content são de um
  rastreio antigo (sigla DTB, jun–jul/2026) e NÃO são usadas. Há 1 linha de teste
  de 2017 que deve ser ignorada.

Colunas esperadas (confira nos dados e me mostre TODAS as colunas reais):
* Meta Ads: Day · Campaign Name · Ad Set Name · Ad Name · Amount Spent ·
  Impressions · Link Clicks · Landing Page Views · Checkouts Initiated · Reach
  (+ opcional "Creative Instagram Permalink" para link do criativo).
* Compradores: Data · Produto · Nome · Telefone · Email · UTM Source · UTM Medium ·
  UTM Campaign · UTM Content · Status · Faturamento (+ outras que existirem).

======================================================================
3. PRODUTOS E REGRAS DE NEGÓCIO
======================================================================
Funil: Anúncio > Página > VSL > Checkout > Compra (front) > Upsell/Downsell > Ascensão.
O "lead" já é a compra do front. Não há etapa de Leads/MQL.

* Front:    [ALTERAR: nome exato do produto front e preço, ex. "Trader Lucrativo - Método Hermann Greb" R$ 297]
* Upsell:   [ALTERAR: nome do upsell, ex. "DNA Expert 6 meses" — ou "não há"]
* Downsell: [ALTERAR: nome do downsell, ex. "DNA Expert 3 meses" — ou "não há"]
* Ascensão: [ALTERAR: nome do produto de ascensão, ex. "Sala Educacional DNA do Trader" — ou "não há"]
  (o código casa por PREFIXO do nome normalizado, sem acento e em minúsculas)
* Imposto do Meta: [ALTERAR: fator, ex. 1.1385 (= +13,85%) — ou 1.0 se não houver]
* Meta de ROAS:   [ALTERAR: ex. 2.0]
* Meta de CAC:    [ALTERAR: ex. 148.5 (= preço do front ÷ meta de ROAS)]
* Status que contam como venda: [ALTERAR: ex. só APPROVED]
  Motivo no caso Hotmart: ela grava a mesma venda 2x (APPROVED e, depois da
  garantia, COMPLETED). Contar as duas duplica. Vendas que só aparecem como
  COMPLETED ficam fora (decisão do cliente).
* Datas de Compradores em DD-MM-AAAA HH:MM: usar só a data, ignorar a hora.
* Receita = coluna Faturamento ("R$ 1.490,71"), exatamente como cai na planilha.
  Parcelamento inteligente da Hotmart: cada parcela é uma linha e conta pelo
  valor da parcela (não converter para preço cheio).
* Mapeamento UTM → Meta (confira nos dados, NÃO assuma):
  UTM Campaign = Campaign Name · UTM Medium = Ad Set Name · UTM Content = Ad Name.
  Para decidir qual coluna UTM carrega o Ad Name: conte, por coluna, quantos
  valores batem exatamente com os Ad Names do Meta. A certa bate quase 100%.

======================================================================
4. ATRIBUIÇÃO DAS VENDAS AO META (regras que evitam venda "sumida")
======================================================================
1. Uma venda é "do Meta" quando o par UTM Campaign + UTM Content casa com
   campanha + anúncio reais da planilha do Meta. Casar SEMPRE pelo par: o mesmo
   nome de anúncio se repete em campanhas diferentes. A venda herda campanha,
   conjunto e anúncio com os nomes do Meta (para cair na mesma linha do gasto).
2. Normalização: sem acento, minúsculas, "+" vira espaço, espaços colapsados
   (a Hotmart às vezes manda "DTL+ | +E4-VEN+").
3. UTM Campaign cortado pela Hotmart (nomes longos chegam com 71/75/79
   caracteres): sem par exato, aceitar a ÚNICA campanha do Meta que começa com o
   UTM recebido (mínimo 20 caracteres) + anúncio exato.
4. UTM Content cortado (nome de anúncio longo): sem par exato, aceitar o ÚNICO
   anúncio daquela campanha cujo nome começa com o UTM (mínimo 20 caracteres) e
   usar o nome completo do Meta.
5. Anúncio ausente da planilha do Meta (a consulta deixou de fora um anúncio ou
   conjunto): se a campanha existe no Meta e o anúncio não, a venda conta na
   campanha real (conjunto pelo UTM Medium) com gasto 0 no anúncio.
6. Vínculo por e-mail: upsell/downsell/ascensão sem UTM própria herdam
   campanha/conjunto/anúncio da compra FRONT do mesmo e-mail (prefere a atribuída
   ao Meta e a mais recente até a data da venda). Produto pós-front de quem não
   comprou o front e não tem UTM do Meta fica fora do funil.
7. Privacidade: nunca expor dado pessoal na página. Nome = primeiro nome +
   inicial; e-mail mascarado (ab***@dominio); telefone vira só UF (pelo DDD) ou
   país (pelo código internacional), campo "loc".

======================================================================
5. LEITURA DAS PLANILHAS (robustez)
======================================================================
* Ler por export CSV: https://docs.google.com/spreadsheets/d/{ID}/export?format=csv&gid={GID}
  Descobrir os gids pela página .../htmlview da planilha.
* Se o export cair na tela de login do Google (planilha com download desativado
  para leitores) ou der HTTP 401, usar automaticamente o endpoint gviz:
  https://docs.google.com/spreadsheets/d/{ID}/gviz/tq?tqx=out:csv&headers=1&gid={GID}
* Várias abas do Meta (META_SOURCES): cada uma com {gid, desde, ate}; colunas
  casadas por NOME do cabeçalho (a ordem pode mudar entre abas).
* Números em formato brasileiro ("1.234,56") e americano ("1234.56").
* Não gravar CSVs no repositório (usar o scratchpad).

======================================================================
6. CONTROLES DE DADOS MANUAIS E ALARMES (para quando a planilha falhar)
======================================================================
* META_MANUAL_ROWS (config): gasto lançado à mão, por dia, para um anúncio que a
  consulta da planilha deixou de fora. Só vale enquanto a planilha não tiver
  NENHUMA linha daquele par campanha+anúncio (nunca conta 2x).
* META_DAY_OVERRIDE (config): gasto de UM DIA inteiro informado à mão (tirado do
  Gerenciador), para quando a planilha trava no meio do dia. Lista
  (CP, nº do anúncio, gasto sem imposto). Substitui o gasto da planilha naquele
  dia anúncio a anúncio, mantendo impressões e cliques. Anúncio fora da lista
  fica com 0. Só vale enquanto o total da planilha no dia for MENOR que o
  informado (quando ela alcança, volta a mandar).
* Alarme de dados (no build): listar as vendas dos últimos 21 dias com UTM do
  funil (começando pela sigla) que não acham gasto na planilha (anúncio ou
  campanha ausente), mais os gastos manuais em uso. Mostrar:
  - botão na topbar "⚠ N vendas sem gasto no Meta" (vermelho) ou
    "⚠ Gasto de DD/MM lançado à mão" / "⚠ Gasto manual em uso" (amarelo), que abre
    um painel com campanha, anúncio, quantidade de vendas, período e o que fazer;
  - aviso ::warning no log do GitHub Actions a cada build.

======================================================================
7. MÉTRICAS (em TODAS as tabelas: diária, campanha, conjunto, anúncio)
======================================================================
Nesta ordem:
Gasto · CPM · CPC · CTR · Custo/Vis. Página · Connect Rate (Vis. Página ÷ Cliques) ·
Checkouts Iniciados · Custo/Checkout · Taxa de Checkout (Checkouts ÷ Vis. Página) ·
Compras Front · CAC · Taxa de Compra (Compras ÷ Checkouts) ·
Conv. LP (Compras ÷ Vis. Página) · ROAS Front · Upsell · Taxa Upsell (Up ÷ Front) ·
Downsell · Taxa Downsell (Down ÷ Front) · ROAS Funil (front+up+down) · Ascensão ·
Taxa Ascensão (Asc ÷ Front) · Faturamento · ROAS Total (com ascensão).
ROAS sempre com 2 casas decimais. Toggle de imposto aplica o fator sobre TODOS
os custos (gasto, CPM, CPC, CAC, ROAS, lucro).

======================================================================
8. PÁGINAS E VISUAL
======================================================================
Menu lateral, nesta ordem: Central de KPIs · Visão Geral · Meta Ads · Relatórios ·
IA Insights. A página inicial é a Visão Geral. Rodapé do menu mostra o build_id.
Topbar: filtro de período (Hoje, Ontem, 3 dias, 7 dias, 14 dias, 30 dias, Este mês,
Mês passado, Máximo e "Selecionar período" com datas personalizadas), Remover Filtros, toggle "Imposto Meta ×[fator]", tema claro/escuro,
"Última atualização: DD/MM/AAAA HH:MM (BRT)", botão de alarme de dados e
"Atualizar Dados".
Cores todas em build/identidade-visual.css (temas claro e escuro, paleta dos
gráficos, mapa de calor); layout em build/estilos.css; lógica em build/app.js.

8.1 Escopo das abas
* Visão Geral = TUDO: toda venda paga de Front/Upsell/Downsell/Ascensão, rastreada
  ou não (inclui orgânico). Gasto, impressões, cliques, visitas e checkouts vêm do Meta.
* Meta Ads = só tráfego: vendas atribuídas ao Meta (seção 4).
* As taxas usam as compras do próprio escopo.

8.2 Visão Geral e Meta Ads (mesma estrutura)
1. "Funil & evolução diária": funil lateral compacto em cards de altura igual
   (mín. 75 px) — Gasto · Impressões (CPM) · Cliques (CPC, CTR) · Visualizações de
   Página (Custo/Vis., Connect Rate) · Checkouts (Custo/Checkout, Taxa) · Compras
   Front (CAC, Taxa Compra, Conv. LP, ROAS Front) · Upsell·Downsell (taxas, ROAS
   Funil) · Ascensão (taxa) · Faturamento (ROAS Total, Ticket Funil, Ticket c/ Asc.).
   Ao lado, gráfico combinado diário (vendas em barras, faturamento/gasto/ROAS em linhas).
2. Funil horizontal "Funil de vendas · do anúncio à ascensão", abaixo do gráfico:
   8 etapas que afinam da esquerda para a direita (alturas decrescentes, cores do
   frio ao quente): Impressões · Cliques · Visitas na página · Visitas no checkout ·
   Vendas Front · Upsell · Downsell · Ascensão. Dentro de cada etapa: número e taxa
   de passagem da etapa anterior (na 1ª, "Freq." = Impressões ÷ Alcance). Abaixo:
   nome e frase simples ("1 a cada 64 clica", "8 a cada 10 abrem a página", "cada
   pessoa viu ~1,2 vezes"; abaixo de 50% usar "1 a cada N", acima "N a cada 10").
   Sem rolagem lateral (testar com 624 px).
3. "Visão macro" (na Meta: "Visão macro · só tráfego Meta Ads"), cards estilo MPI,
   cabendo numa tela (~500 px de altura):
   - Investimento · ticket (5 cards): Investimento gerenciador (sem imposto) ·
     Investimento c/ imposto · Ticket Méd. Funil ((front+up+down) ÷ compradores do
     front) · Ticket Méd. c/ Ascensão · Origem (Geral: Front via Meta × sem rastreio;
     Meta: vendas ligadas por e-mail);
   - Só Front (verde): Vendas (CAC) · Faturamento · ROAS · Lucro;
   - Front + Upsell + Downsell (amarelo): Vendas · Faturamento · ROAS · Lucro;
   - Front + Up + Down + Ascensão (roxo): Vendas · Faturamento · ROAS · Lucro;
   - Produtos isolados: Front · Upsell · Downsell · Ascensão (qtd, R$, taxa, ROAS).
   Lucro = faturamento − investimento (vermelho quando negativo). Sem orderbump.
4. "Indicadores por dia": tabela diária com todas as métricas da seção 7 e linha Total.
5. Só na Meta Ads: "Faturamento por anúncio & vendas por produto" (gráficos) e
   "Otimização · Campanha → Conjunto → Anúncio" (tabelas que abrem em árvore; clicar
   numa campanha filtra conjuntos e anúncios) e "Compradores" (lista com nome
   mascarado, produto, valor, data, campanha/anúncio, busca).
Mapa de calor em TODAS as colunas de métrica: custos em vermelho (maior = pior),
volumes/taxas em verde, ROAS em amarelo (maior = melhor). Linha Total sem cor.

8.3 Central de KPIs (fundo sempre escuro, estilo HUD tecnológico)
* Globo 3D girando (canvas; d3-array@3, d3-geo@3, topojson-client@3 e
  world-atlas@2 land-110m via cdn.jsdelivr.net, carregados sob demanda):
  continentes em pontos, projeção ortográfica, vendas plotadas por local
  (UF pelo DDD do telefone; país pelo código internacional).
  - Arrastar em qualquer direção para girar; zoom com Cmd/Ctrl + roda do mouse e
    pinça do trackpad (Mac) e pinça de dois dedos (iPad); duplo clique volta ao zoom padrão.
  - Clicar num ponto abre um quadro HUD menor ligado ao ponto por uma linha
    tecnológica animada: investimento estimado, faturamento, lucro, ROAS e vendas
    daquele local. Investimento por local é ESTIMADO = gasto do período × participação
    do local nas vendas front (o Meta não dá gasto por estado).
  - Chips de período no globo (Hoje · Ontem · 3 dias · 7 dias · Mês) e lista dos
    locais com mais vendas. O período escolhido no globo também manda no número
    grande dos 4 quadros HUD.
* 4 quadros HUD com cantos chanfrados: ROAS (geral grande; Meta hoje, ontem, 3d,
  semana, mês pequenos) · Investido · Faturamento · Lucro (número grande + ontem/3d/7d/mês).
* Quadro inferior: melhores campanhas → conjuntos → criativos (top 5 campanhas ×
  3 conjuntos × 2 anúncios) e melhores criativos isolados (top 12: ROAS, CAC,
  ticket, vendas e melhor campanha). Só entra quem vendeu; ordenado por ROAS.
  Chips de período próprios.
* Preferências de período salvas no localStorage.

8.4 Relatórios (entre Meta Ads e IA Insights; tudo calculado no navegador)
* Cards "Visão geral" (todas as vendas) e "Tráfego" (só Meta), com Ticket Méd.
  Funil e Ticket Méd. c/ Ascensão separados.
* "Funil dia a dia" (tabela Total | Ads), "Visão por campanha".
* "Anúncios · destaques e alertas": Top 10 anúncios e Piores 5, ranqueados por ROAS
  (CAC desempata), só com gasto no período; link do criativo (coluna permalink).
* Cores por meta SÓ em CAC e ROAS: vermelho/amarelo/verde/ciano conforme
  desempenho (ROAS = valor ÷ meta; CAC = meta ÷ valor), faixas 0,70 e 1,30.
* "Briefing do Gestor": textos por período pré-gerados por IA e lidos de
  build/relatorios.json (sem chamada de API no navegador). Duas etapas por dia:
  23:50 BRT o workflow gerar-relatorios-metrics.yml busca as planilhas e commita
  build/relatorios_metrics.json (só números, com top 10 anúncios); 23:59 BRT uma
  Routine do Claude Code lê esse arquivo e escreve os 9 briefings seguindo
  build/GUIA-RELATORIOS.md. Sem o JSON, a aba mostra tudo menos o briefing.

8.5 IA Insights
* Análise do funil e das estruturas ativas pelo Claude, via Cloudflare Worker
  (ia-worker/worker.js), nome do Worker: [ALTERAR: ex. hermann-trader-lucrativo-ia-insights].
* Resultado salvo no KV (INSIGHTS_KV): todo visitante vê o mesmo insight. Senha só
  para GERAR (POST); ler é público (GET). IA_WORKER_URL fica "" até os secrets existirem.
* Usar sempre o modelo Claude mais recente e capaz disponível.

8.6 Atualização da página
* A página NÃO recarrega sozinha. A cada 5 min (e 15 s após abrir, e ao voltar
  para a aba) consulta a versão publicada com cache:'no-store', compara
  <meta name="build"> com o build carregado e mostra "Novos dados publicados ·
  Atualizar agora / Depois" (location.replace com ?t= para furar cache).

======================================================================
9. ARQUITETURA (o build NÃO agrega: emite linhas cruas, o navegador calcula)
======================================================================
build/build.py           engine: lê planilhas, atribui vendas, alertas, costura os arquivos
build/config.py          config do cliente (IDs, gids, META_SOURCES, regras, rótulos, metas,
                         META_MANUAL_ROWS, META_DAY_OVERRIDE, IA_WORKER_URL)
build/config.example.py  modelo comentado
build/template.html      esqueleto (__STYLES__ / __APP_JS__ / __DATA_JSON__ / __BUILD_ID__)
build/identidade-visual.css  todas as cores
build/estilos.css        layout
build/app.js             lógica + gráficos (Chart.js 4.4.1 via CDN)
build/gerar_relatorios.py  números por período para os briefings
build/GUIA-RELATORIOS.md   passo a passo da Routine dos briefings
.github/workflows/deploy.yml                  build + Pages
.github/workflows/deploy-worker.yml           Worker da IA (cria o KV sozinho)
.github/workflows/gerar-relatorios-metrics.yml  23:50 BRT
ia-worker/worker.js, ia-worker/wrangler.toml
CLAUDE.md, AGENTS.md, README.md, GUIA-REPLICACAO.md, SETUP-CRON.md, SETUP-IA.md
Dados emitidos: meta[] {d, camp, adset, ad, sp, im, cl, pv, ck, rc},
sales[] {d, camp, adset, ad, prod, k (front/up/down/asc), val, main, meta, lk, nm, em, loc},
ad_links, alertas, briefings, build {build_id, generated_at_brt, today, tax_factor, rótulos, metas}.

======================================================================
10. AUTOMAÇÃO E PUBLICAÇÃO (100% na nuvem)
======================================================================
* Build no GitHub Actions publicando no GitHub Pages; nada no meu PC.
* deploy.yml com build e deploy em JOBS SEPARADOS (deploy com needs: build-deploy),
  upload-pages-artifact@v5 + deploy-pages@v5, configure-pages com enablement: true,
  permissions {contents: read, pages: write, id-token: write}. Não usar "re-run"
  (duplica o artefato github-pages).
* Disparo a cada 30 min pelo cron-job.org (workflow_dispatch só existe na main).
* Configure por API o que der (Actions habilitado, workflow permissions read/write,
  Pages com build_type "workflow"). Se algum passo falhar por permissão do token,
  me diga exatamente qual escopo falta — não contorne silenciosamente.
* Commite no branch da sessão e envie o mesmo commit para a main; o push dispara o
  primeiro build. Acompanhe pela API de runs e me diga se ficou verde.
* Nunca commitar token, secret ou CSV. Secrets do Worker só no GitHub:
  CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID, ANTHROPIC_API_KEY, INSIGHTS_PASSWORD.

======================================================================
11. TESTE ANTES DE PUBLICAR
======================================================================
* python build/build.py --out <scratchpad>/index.html (lendo as planilhas) e
  node --check build/app.js.
* Screenshots (Playwright) de todas as abas, temas claro e escuro, sem erro de
  console; funil horizontal sem rolagem; Visão macro sem cortes; globo girando,
  com clique, arraste e zoom.
* Conferir números de hoje: gasto da planilha = gasto da dash; vendas APPROVED da
  planilha = vendas da dash; listar as vendas de hoje por criativo.
* Rodar python build/gerar_relatorios.py sem erro.
* Ao final, grep -rn "PREENCHER" . não pode retornar nada fora do checklist.

======================================================================
12. ENTREGAR NO FINAL
======================================================================
1. Confirmação de que o grep PREENCHER zerou e o build rodou sem erros.
2. Status do primeiro build do GitHub Actions (verde?), disparado pelo push.
3. Valores do cron-job.org (a cada 30 min), cada item em bloco separado para
   copiar, nome do header e valor em blocos diferentes:
   - URL: https://api.github.com/repos/[ALTERAR: owner]/[ALTERAR: repo]/actions/workflows/deploy.yml/dispatches
   - Método: POST
   - Headers: Accept = application/vnd.github+json · Authorization = Bearer TOKEN_AQUI ·
     X-GitHub-Api-Version = 2022-11-28 · Content-Type = application/json
   - Body: {"ref":"main"}
   - Resposta esperada 204. 401 = token ausente/inválido (conferir "Bearer ", espaço
     no fim e "HTTP authentication" do cron-job.org desligada); 403/404 = token sem
     Actions: Read and write neste repo.
   O token fine-grained (só este repo, Actions: Read and write) eu gero e cadastro
   só no cron-job.org. Use TOKEN_AQUI para eu saber onde substituir.
4. URL pública: https://[ALTERAR: owner].github.io/[ALTERAR: repo]/
5. Lista dos pontos de atenção encontrados nos dados (colunas, sigla, coluna UTM do
   anúncio, intervalo de datas de cada aba, produtos e status), com data da verificação.
```

---

## Observações

- **Campos `[ALTERAR: ...]`:** são os únicos que mudam de um cliente para outro. Os
  exemplos entre parênteses são os valores do Hermann.
- **Planilhas (seção 2):** já vêm preenchidas com as do Hermann (Meta Ads em 2 abas +
  aba hotmart). Para replicar a mesma dash, não precisa mexer. Para outro cliente,
  troque links, abas, gids e datas de corte.
- **Problemas que já aconteceram e o prompt já previne:**
  - UTM cortado pela Hotmart (campanha e anúncio);
  - anúncio que a consulta da planilha deixou de fora (AD_061 da CP13);
  - planilha do Meta travada no meio do dia (29/12);
  - vendas em dobro por APPROVED + COMPLETED;
  - página em cache sem mostrar o build novo.
- **O que nenhum código resolve:** se a consulta que alimenta a planilha do Meta para de
  atualizar ou deixa campanhas de fora, a correção é na planilha. A dash só avisa pelo
  botão de alarme.
- **Frequência:** o alcance da planilha é por dia e por anúncio. Por isso a soma conta a
  mesma pessoa mais de uma vez, e a frequência sai um pouco abaixo da do Gerenciador.
