# Pontualidade dos voos domésticos no Brasil

> **Status:** em andamento — etapa **Plan** concluída.

**Pergunta de negócio:** nas rotas domésticas de maior movimento, quais combinações de companhia, horário e aeroporto chegam no horário com mais frequência?

**Para quem:** um gestor de viagens corporativas que hoje compra passagens pelo menor preço e vê funcionários perdendo compromissos por atraso.

**Achado principal:** [em andamento]

**Recomendação:** [em andamento]

## Processo (PACE)

| Etapa | Documento |
|---|---|
| Plan | [docs/01-plan.md](docs/01-plan.md) |
| Analyze | [em andamento] |
| Construct | [em andamento] |
| Execute | [em andamento] |

Decisões e alternativas: [docs/decisoes.md](docs/decisoes.md)

## Dados

ANAC — Voo Regular Ativo (VRA). Os dados brutos não ficam no repositório: são baixados pelo pipeline.

## Estrutura

```
docs/        plano, dicionário de dados, decisões
pipeline/    download, carga e transformação (Python + SQL)
notebooks/   exploração e testes de hipótese
app/         dashboard (Streamlit)
portfolio/   resumo do projeto para jordandata.com.br
data/raw/    dados brutos (fora do Git)
```

## Stack

Python · pandas · PostgreSQL · SQL · Docker · Jupyter · Streamlit

## Como rodar

**Pré-requisitos:** [Python 3.11+](https://www.python.org/downloads/), [Git](https://git-scm.com/) e Docker com Compose ([Docker Engine](https://docs.docker.com/engine/install/) no Linux, [Docker Desktop](https://docs.docker.com/desktop/) no Windows).
Passo a passo da instalação e problemas comuns: [docs/ambiente.md](docs/ambiente.md).

**1. Clonar e criar o ambiente Python**

```bash
git clone https://github.com/<usuario>/pontualidade-voos-brasil.git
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
python pipeline/download_vra.py     # baixa jan a out/2026 da ANAC para data/raw/vra/ (~270 MB)
python pipeline/carga_raw.py        # copia os CSVs para o schema raw do PostgreSQL
python pipeline/executar_sql.py     # cria as camadas seguintes (staging, ...) a partir de pipeline/sql/
python pipeline/relatorio_qualidade.py   # atualiza docs/qualidade-dos-dados.md (funil de limpeza)
```

[próximas etapas em andamento]
