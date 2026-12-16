# Pontualidade dos voos domésticos no Brasil

[![Abrir o dashboard](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pontualidade-voos-brasil.streamlit.app)

**Pergunta de negócio:** nas 10 rotas entre capitais com mais voos, qual combinação de companhia, horário e aeroporto um gestor de viagens deve comprar para o funcionário chegar no horário?

**Para quem:** um gestor de viagens corporativas que hoje compra passagens pelo menor preço e pelo costume, e vê funcionários perdendo compromissos por atraso.

**Achado principal:** o horário pesa mais que a companhia. Voos da manhã cedo (6h–9h) chegam no horário em **87,7%** das vezes, contra **74,1%** à noite, e o padrão se repete em **20 de 20** sentidos de rota. A pior combinação é **LATAM em Guarulhos: 70,8%**.

**Recomendação:** comprar voos da **manhã cedo**, por **Congonhas ou Santos Dumont**, e **evitar LATAM em Guarulhos**. Escolher a melhor combinação de cada rota eleva a pontualidade em **15 p.p.** na rota típica. Na rota São Paulo → Rio, a Azul de manhã cedo, de Congonhas para o Santos Dumont, chega no horário em **93,9%** dos voos, e a LATAM à noite, de Guarulhos para o Galeão, em **60,0%**.

![Dashboard: recomendação de compra para a rota São Paulo → Rio de Janeiro](docs/dashboard.png)

## Resultados das hipóteses

Pontual = chegada até 15 min do previsto; cancelado conta como não pontual. Período: jan–out/2026, 193.618 voos nas 10 rotas.

| Hipótese | Resultado | Evidência |
|---|---|---|
| **H1 — horário:** voos cedo são mais pontuais | ✅ Confirmada | Manhã cedo 87,7% × tarde 77,5% × noite 74,1%, sem sobreposição dos IC 95%; vale em 20 de 20 sentidos de rota |
| **H2 — companhia:** a diferença é real, não variação mensal | ✅ Confirmada para a LATAM | No mesmo mês, rota e horário, a Gol vence a LATAM em 70% das comparações e a Azul em 65% (~5 p.p.); Gol × Azul empatam (53%) |
| **H3 — aeroporto:** em SP e no Rio, o aeroporto muda a pontualidade | ✅ Confirmada, mas depende da companhia | Na mesma companhia, Congonhas vence Guarulhos em 76% das comparações para a LATAM (+9,8 p.p.) e 66% para a Gol; para a Azul, empate |

**Robustez:** o ranking das companhias e a queda à tarde e à noite se mantêm com o limite de 30 min (o da ANAC) e sem os cancelamentos. A correlação de Spearman entre os rankings fica entre 0,82 e 0,98.

**Limitações:** os dados mostram o padrão, não a causa (o efeito cascata é a explicação provável para a H1). A folga na grade (55,5% dos voos chegam antes do previsto) faz companhias parecerem mais pontuais sem operar melhor. O ganho de 15 p.p. tende a estar um pouco inflado por ser o máximo entre várias combinações. E são só 10 meses e 10 rotas.

## Processo (PACE)

| Etapa | O que tem | Onde |
|---|---|---|
| **Plan** | Problema, decisor, pergunta SMART, métrica, hipóteses | [docs/01-plan.md](docs/01-plan.md) |
| **Analyze** | Dicionário de dados, funil de limpeza, exploração das 10 rotas | [docs/dicionario-de-dados.md](docs/dicionario-de-dados.md), [docs/qualidade-dos-dados.md](docs/qualidade-dos-dados.md), [notebooks/01](notebooks/01-inspecao-dados-brutos.ipynb), [notebooks/02](notebooks/02-eda.ipynb) |
| **Construct** | Mart de pontualidade, testes de H1–H3 com comparação pareada, sensibilidade | [pipeline/sql/](pipeline/sql/), [notebooks/03](notebooks/03-hipoteses.ipynb) |
| **Execute** | Storytelling, recomendação por rota, dashboard | [notebooks/04](notebooks/04-storytelling.ipynb), [docs/dashboard.md](docs/dashboard.md), [app/app.py](app/app.py) |

As 19 decisões do projeto, com as alternativas descartadas e o motivo de cada uma, estão em [docs/decisoes.md](docs/decisoes.md).

## Pipeline

```
ANAC (VRA, 10 CSVs mensais, 852 mil linhas)
  │  pipeline/download_vra.py        download idempotente + manifesto SHA-256
  ▼
data/raw/vra/
  │  pipeline/carga_raw.py           COPY para o PostgreSQL
  ▼
raw.vra                              cópia fiel, tudo como texto
  │  pipeline/sql/10_staging_vra.sql, 15_..., 20_limpeza_vra.sql
  ▼
staging.vra_limpa                    tipos, nomes, escopo, duplicatas (658 mil voos)
  │  pipeline/sql/30_marts_pontualidade.sql
  ▼
marts.pontualidade                   contagens por mês × rota × aeroportos × companhia × faixa
  │                         │
  │ notebooks 03 e 04       │ pipeline/exportar_marts.py → app/dados/pontualidade.parquet
  ▼                         ▼
testes de hipótese          dashboard Streamlit (Community Cloud)
e portfolio/charts/*.csv
```

O mart guarda **contagens, não percentuais**: qualquer agrupamento vira soma ÷ soma, porque tirar a média de percentuais dá resultado errado quando os grupos têm tamanhos diferentes.

## Estrutura

```
docs/        plano, dicionário de dados, qualidade, decisões, especificação do dashboard
pipeline/    download, carga, SQL (staging e marts), relatório de qualidade, exportação
notebooks/   inspeção, exploração, hipóteses, storytelling
app/         dashboard Streamlit + dados exportados (Parquet)
portfolio/   card, case e dados dos gráficos para jordandata.com.br
data/raw/    dados brutos (fora do Git)
```

## Stack

Python · pandas · SQL · PostgreSQL · Docker · Jupyter · matplotlib · Streamlit · Altair

## Como rodar

**Pré-requisitos:** [Python 3.11+](https://www.python.org/downloads/), [Git](https://git-scm.com/) e Docker com Compose ([Docker Engine](https://docs.docker.com/engine/install/) no Linux, [Docker Desktop](https://docs.docker.com/desktop/) no Windows).
Passo a passo da instalação e problemas comuns: [docs/ambiente.md](docs/ambiente.md).

> Só quer ver o resultado? Abra o [dashboard](https://pontualidade-voos-brasil.streamlit.app). Para rodar só o dashboard localmente, pule para o passo 5: os dados exportados já estão no repositório.

**1. Clonar e criar o ambiente Python**

```bash
git clone https://github.com/JordanZitzke/pontualidade-voos-brasil.git
cd pontualidade-voos-brasil
```

| Linux / macOS | Windows (PowerShell) |
|---|---|
| `python3 -m venv .venv` | `py -m venv .venv` |
| `source .venv/bin/activate` | `.venv\Scripts\Activate.ps1` |

```bash
pip install -r requirements.txt
```

**2. Configurar as variáveis e subir o banco**

| Linux / macOS | Windows (PowerShell) |
|---|---|
| `cp .env.example .env` | `copy .env.example .env` |

Edite o `.env` e troque a senha. Depois:

```bash
docker compose up -d
docker compose ps        # aguarde o status "(healthy)"
```

**3. Pipeline de dados**

```bash
python pipeline/download_vra.py          # baixa jan a out/2026 da ANAC para data/raw/vra/ (~270 MB)
python pipeline/carga_raw.py             # copia os CSVs para o schema raw do PostgreSQL
python pipeline/executar_sql.py          # cria staging, limpeza e marts a partir de pipeline/sql/
python pipeline/relatorio_qualidade.py   # atualiza docs/qualidade-dos-dados.md (funil de limpeza)
```

**4. Análise**

```bash
jupyter lab
```

Rode os notebooks em ordem (`01` a `04`). O `04-storytelling` também atualiza os CSVs de `portfolio/charts/`.

**5. Dashboard**

```bash
python pipeline/exportar_marts.py   # atualiza app/dados/pontualidade.parquet (precisa do banco)
streamlit run app/app.py            # abre em http://localhost:8501
```

O deploy no Streamlit Community Cloud usa `app/app.py` e as dependências enxutas de `app/requirements.txt`. Cada `git push` na `main` atualiza o app publicado.

## Dados

ANAC, [Voo Regular Ativo (VRA)](https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/voos-e-operacoes-aereas/voo-regular-ativo-vra/62-voo-regular-ativo-vra), jan–out/2026. Os dados brutos não ficam no repositório: são baixados pelo pipeline. O mart agregado (130 KB) fica versionado em `app/dados/` para o dashboard funcionar sem banco.

## Licença

[MIT](LICENSE)
