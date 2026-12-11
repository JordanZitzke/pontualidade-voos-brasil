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

[em andamento]
