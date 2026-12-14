# Prompt de replicação — Dashboard de Tráfego Pago (Funil VSL)

Este arquivo guarda o **prompt pronto** para criar uma cópia desta dashboard
(Hermann Greb · Desafio Trader Lucrativo), do jeito que ela está hoje. Para
replicar, só troque os **links das planilhas**.

## Como usar

1. **Crie o repositório novo a partir deste** (`scale-ag/dash-hermann-trader-lucrativo`):
   - Com o repositório marcado como template (Settings → General → ✅ *Template
     repository*): botão **Use this template → Create a new repository**.
   - Sem template: **Import repository** no GitHub, colando a URL deste repo.
   O repositório novo já nasce com a engine final (todas as melhorias abaixo).
2. Abra uma sessão do Claude Code com o **repositório novo** como origem.
3. Cole o prompt abaixo e preencha **só** o bloco "FONTES DE DADOS".

---

## PROMPT (copie a partir daqui)

```
Criar dashboard de controle de tráfego pago replicando a dashboard
scale-ag/dash-hermann-trader-lucrativo (versão final), do jeito que ela está hoje.

O repositório novo já foi criado por mim a partir dela e é a origem desta sessão
(owner/repo = o do git remote). Ele já traz a engine final; você só precisa
trocar as fontes de dados e o que depender delas.

======================================================================
FONTES DE DADOS — ÚNICO CAMPO A TROCAR (somente leitura, nunca modificar)
======================================================================
* Meta Ads:     {{COLE AQUI O LINK DA PLANILHA DO META ADS}}
  - Aba a usar: {{NOME DA ABA DO META ADS}}
* Compradores:  {{COLE AQUI O LINK DA PLANILHA DE COMPRADORES (HOTMART)}}
  - Aba a usar: {{NOME DA ABA DE COMPRADORES}}
======================================================================

ANTES DE EDITAR (mostre o resultado, o plano e ESPERE minha aprovação)
1. Confirme que a engine é a versão final: `build/app.js` tem `renderMacro`,
   `renderHFunnel` e `hfPhrase`; `build/build.py` tem `PAID_STATUSES`,
   `product_kind` e `LINK_BY_EMAIL`; `.github/workflows/deploy.yml` tem os jobs
   `build-deploy` e `deploy` com `upload-pages-artifact@v5` e `deploy-pages@v5`.
   Se faltar algo, implemente conforme a seção "O QUE A DASHBOARD FAZ".
2. Rode: grep -rn "PREENCHER" .
3. Baixe as abas via export CSV (o sandbox alcança docs.google.com):
   `https://docs.google.com/spreadsheets/d/{ID}/export?format=csv&gid={GID}`.
   Descubra o gid de cada aba pela página `.../htmlview` da planilha (nomes e gids
   das abas aparecem lá). Use SÓ as abas informadas.
4. Identifique e me mostre:
   - o nome de TODAS as colunas de cada planilha;
   - a SIGLA do funil a partir do Campaign Name (1º trecho antes de " | ").
     Se houver mais de uma sigla, me pergunte antes de prosseguir;
   - qual coluna UTM carrega o Ad Name: conte, por coluna, quantos valores batem
     exatamente com os Ad Names do Meta (a certa bate quase 100%, as outras 0).
     O match é sempre o par UTM Campaign + coluna do anúncio;
   - os produtos e preços da aba de compradores e os status existentes;
   - o período de cada aba (a do Meta costuma começar depois da de vendas).
5. Se produtos, status, formato de data ou colunas forem diferentes das
   PREMISSAS abaixo, me pergunte antes de seguir.
6. Não grave CSVs no repositório (use o scratchpad).

PREMISSAS (iguais à dashboard atual — manter, salvo diferença nos dados)
* Cliente/projeto: Hermann Greb · Funil: Desafio Trader Lucrativo · Subtítulo: Funil VSL
* Funil VSL de venda direta: Anúncio > Página > VSL > Checkout > Compra (front)
  > Upsell/Downsell > Ascensão. Não há etapa de Leads/MQL.
* Produtos (prefixo do nome normalizado, sem acento e em minúsculas):
  - Front:    "Trader Lucrativo - Método Hermann Greb" (R$ 297) → MAIN_PRODUCT_PREFIX = "trader lucrativo"
  - Upsell:   "DNA Expert 6 meses"                         → UPSELL_PREFIX   = "dna expert 6"
  - Downsell: "DNA Expert 3 meses"                         → DOWNSELL_PREFIX = "dna expert 3"
  - Ascensão: "Sala Educacional DNA do Trader"             → ASCENSAO_PREFIX = "sala educacional dna do trader"
* Status: contar SÓ "APPROVED" (PAID_STATUSES = ("approved",), COUNT_ALL_AS_PAID = False).
  A Hotmart grava a mesma venda 2x (APPROVED e depois COMPLETED) — contar as duas duplica.
* Datas da aba de compradores em DD-MM-AAAA HH:MM → usar só a data (ignorar a hora).
* Receita = coluna "Faturamento" (formato "R$ 1.490,71"), exatamente como cai na
  planilha. Parcelamento inteligente da Hotmart: cada parcela é uma linha e conta
  como uma venda pelo valor da parcela (não converter para preço cheio).
* Vendas que aparecem só como COMPLETED (sem linha APPROVED) ficam FORA (decisão do cliente).
* A Hotmart CORTA o UTM Campaign de nomes longos e às vezes troca espaço por "+":
  o casamento trata "+" como espaço e, sem par exato, aceita a ÚNICA campanha do
  Meta que começa com o UTM recebido (mín. 20 caracteres) + anúncio exato.
* Confira o intervalo de datas da aba do Meta (a consulta que a alimenta pode trazer
  só os dias recentes) e me avise se ele não cobrir o período das vendas.
* Cruzamento por e-mail (LINK_BY_EMAIL = True): upsell/downsell/ascensão sem UTM
  própria herdam campanha/conjunto/anúncio da compra FRONT do mesmo e-mail
  (prefere a atribuída ao Meta e a mais recente até a data da venda).
* Imposto Meta: TAX_FACTOR = 1.1385 (rótulo "Imposto Meta ×1,1385").
* Metas (aba Relatórios): ROAS_TARGET = 2.0 · CAC_TARGET = 148.5 (ROAS 2 sobre o front de R$ 297).
* IA Insights: Worker "<nome-do-repo-sem-dash>-ia-insights" em ia-worker/wrangler.toml;
  IA_WORKER_URL fica "" até eu cadastrar os secrets da Cloudflare/Anthropic.

O QUE A DASHBOARD FAZ (manter tudo; implementar se faltar)
1. Separação de escopo:
   - Visão Geral = TUDO: toda venda APPROVED de Front/Upsell/Downsell/Ascensão,
     rastreada ou não (inclui orgânico). Gasto/Impressões/Cliques/Visitas/Checkouts
     vêm do Meta.
   - Meta Ads = só tráfego: venda com UTM Campaign+Ad Name de um anúncio real do
     Meta, OU cujo comprador fez o Front por um anúncio (cruzamento por e-mail).
     A venda herda campanha/conjunto/anúncio reais do Meta (mesma linha do gasto).
   - Taxas usam as compras do próprio escopo.
2. Métricas em TODAS as tabelas (diária, campanha, conjunto, anúncio), nesta ordem:
   Gasto · CPM · CPC · CTR · Custo/Vis. Página · Connect Rate (Vis. Página/Cliques) ·
   Checkouts Iniciados · Custo/Checkout · Taxa Checkout (Checkouts/Vis. Página) ·
   Compras Front · CAC · Taxa Compra (Compras/Checkouts) · Conv. LP (Compras/Vis. Página) ·
   ROAS Front · Upsell · Taxa Upsell (Up/Front) · Downsell · Taxa Downsell (Down/Front) ·
   ROAS Funil (front+up+down) · Ascensão · Taxa Ascensão (Asc/Front) · Faturamento ·
   ROAS Total (com ascensão). ROAS sempre com 2 casas decimais.
3. Mapa de calor em TODAS as colunas de métrica: custos em vermelho (maior = pior),
   volumes/taxas em verde e ROAS em amarelo (maior = melhor). Linha Total sem cor.
4. Funil lateral (cards): Gasto · Impressões (CPM) · Cliques (CPC, CTR) · Visualizações
   de Página (Custo/Vis., Connect Rate) · Checkouts Iniciados (Custo/Checkout, Taxa
   Checkout) · Compras Front (CAC, Taxa Compra, Conv. LP, ROAS Front) · Upsell·Downsell
   (taxas, ROAS Funil) · Ascensão (taxa) · Faturamento (ROAS Total, Ticket Méd. Funil,
   Ticket Méd. c/ Ascensão). Indicadores quebram linha (nada cortado).
5. Funil horizontal "Funil de vendas · do anúncio à ascensão", logo abaixo da tabela
   diária, nas abas Visão Geral e Meta Ads:
   - 8 etapas da esquerda p/ direita afinando como funil (alturas fixas decrescentes,
     cores frio → quente): Impressões · Cliques · Visitas na página · Visitas no
     checkout · Vendas Front · Vendas Upsell · Vendas Downsell · Vendas Ascensão;
   - DENTRO de cada etapa: o número e a taxa de passagem vinda da etapa anterior
     (CTR, Connect, Checkout, Compra, Upsell, Downsell, Ascensão). Na 1ª etapa
     (Impressões) vai "Freq." = Impressões ÷ Alcance (coluna Reach do Meta);
   - ABAIXO de cada etapa: o nome e uma frase simples para criança entender
     ("1 a cada 64 clica", "8 a cada 10 abrem a página", "cada pessoa viu ~1,2 vezes";
     abaixo de 50% usar "1 a cada N", acima "N a cada 10", acima de 100% "mais
     vendas do que compradores do Front");
   - sem rolagem lateral: ocupa só a largura do painel (testar com 624 px de largura).
6. Bloco "Visão macro" (estilo cards MPI), abaixo do 1º bloco, nas duas abas
   (na Meta: "Visão macro · só tráfego Meta Ads"), compacto para caber inteiro numa
   tela com folga (~500 px de altura de 1280×720 a 1920×1080), valores sem quebrar:
   - Investimento · ticket médio (5 cards): Investimento gerenciador (sem imposto) ·
     Investimento c/ imposto (+13,85%) · Ticket Méd. Funil ((front+up+down) ÷
     compradores do front) · Ticket Méd. c/ Ascensão · Origem (Geral: vendas Front via
     Meta × sem rastreio; Meta: vendas ligadas por e-mail);
   - Só Front (verde): Vendas (CAC) · Faturamento (ticket) · ROAS · Lucro;
   - Front + Upsell + Downsell (amarelo): Vendas (quebra up/down) · Faturamento
     (R$ up · R$ down) · ROAS · Lucro;
   - Front + Upsell + Downsell + Ascensão (roxo): Vendas · Faturamento (R$ ascensão) ·
     ROAS · Lucro;
   - Produtos isolados: Front · Upsell · Downsell · Ascensão (qtd, R$, taxa, ROAS).
   Lucro = faturamento − investimento (vermelho quando negativo). ROAS/CAC/Lucro
   seguem o toggle de imposto. Sem orderbump.
7. Aba Relatórios: cards com Ticket Méd. Funil e Ticket Méd. c/ Ascensão separados;
   cores por meta só em CAC e ROAS.
8. Página não recarrega sozinha: aviso "Novos dados publicados · Atualizar agora"
   (cache-bust por <meta name="build">). Tema claro/escuro.

ARQUIVOS A ATUALIZAR COM OS DADOS NOVOS
* build/config.py: SPREADSHEET_ID, SPREADSHEET_ID_SALES, GID_META, GID_SALES (+ qualquer
  premissa que os dados mostrarem diferente, só após minha aprovação).
* CLAUDE.md, AGENTS.md, README.md: tabela de planilhas/gids/abas, colunas reais,
  pontos de atenção (com a data da verificação), sigla e convenção de nomes de
  campanha/conjunto/anúncio, URL pública.
* Apague build/relatorios_metrics.json e build/relatorios.json (se existirem): são
  números/briefings do funil antigo; o workflow de relatórios recria com os dados novos.
* config.js, SETUP-CRON.md: owner/repo novos (token como TOKEN_AQUI);
  ia-worker/wrangler.toml: nome do Worker.
* Ao final, o grep do checklist do CLAUDE.md não pode retornar nada.

TESTE LOCAL (antes de publicar)
* python build/build.py --meta-file <meta.csv> --sales-file <sales.csv> --out <scratchpad>/dist/index.html
* node --check build/app.js
* Screenshot (Playwright) das abas Visão Geral e Meta Ads, temas claro/escuro,
  sem erro de console; conferir funil horizontal sem rolagem e Visão macro sem cortes.
* python build/gerar_relatorios.py com os mesmos CSVs (precisa rodar sem erro).

PUBLICAÇÃO (100% na nuvem, GitHub Actions → GitHub Pages)
* Commite no branch de desenvolvimento da sessão e envie o mesmo commit para a main.
  O push que preenche os dados dispara o primeiro build automaticamente (sem
  workflow_dispatch manual). Acompanhe a execução pela API de runs e me diga se ficou verde.
* O sandbox NÃO consegue chamar a API de Actions/Pages (permissões, Pages, dispatch):
  não tente contornar. Não é necessário: o deploy.yml declara as próprias permissões
  e liga o Pages sozinho (configure-pages com enablement: true). Se o Pages ainda
  não existir, me peça para ligar Settings → Pages → Source: GitHub Actions.
* deploy.yml: build e deploy em JOBS SEPARADOS (deploy com needs: build-deploy) e
  upload-pages-artifact@v5 + deploy-pages@v5. Com v4 e tudo no mesmo job, o deploy
  falhava com "Fetching artifact metadata failed". Não use "re-run": a reexecução
  duplica o artefato ("Multiple artifacts named github-pages").
* O workflow "Deploy IA Worker" fica vermelho até eu cadastrar os 4 secrets
  (CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID, ANTHROPIC_API_KEY, INSIGHTS_PASSWORD) — não afeta a dashboard.

ENTREGAR NO FINAL
1. Confirmação de que o grep do checklist zerou e o build rodou sem erros.
2. Status do primeiro build do GitHub Actions (verde?), disparado pelo push.
3. Valores do cron-job.org (a cada 30 min), cada item em bloco separado para copiar,
   com nome do header e valor em blocos diferentes:
   - URL: https://api.github.com/repos/<owner>/<repo>/actions/workflows/deploy.yml/dispatches
   - Método: POST
   - Headers: Accept = application/vnd.github+json · Authorization = Bearer TOKEN_AQUI ·
     X-GitHub-Api-Version = 2022-11-28 · Content-Type = application/json
   - Body: {"ref":"main"}
   - Resposta esperada: 204. 401 = token não enviado/inválido (conferir "Bearer ",
     espaço no fim e deixar desligada a "HTTP authentication" do cron-job.org);
     403/404 = token sem Actions: Read and write neste repo.
   (Eu gero o token fine-grained — só este repo, Actions: Read and write — e cadastro
   só no cron-job.org; nunca no chat nem no repositório.)
4. URL pública do dashboard (https://<owner>.github.io/<repo>/).
```

---

## Observações

- O prompt parte da **versão final desta dashboard**. Se um dia for usado a
  partir do template genérico original, a seção "O QUE A DASHBOARD FAZ" serve de
  especificação completa para recriar tudo.
- Valores que **não** mudam por padrão (produtos, imposto, metas, regras de
  status/parcelas) estão em "PREMISSAS". Se o novo funil tiver outros produtos,
  o Claude vai identificar nos dados e perguntar antes de seguir.
- Limitação conhecida da Frequência: o alcance da planilha é diário/por anúncio, então
  a soma conta a mesma pessoa mais de uma vez e a frequência sai um pouco abaixo
  da do Gerenciador.
