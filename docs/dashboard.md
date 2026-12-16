# Dashboard — especificação

Layout de referência para o dashboard Streamlit (passo 13). Mockup com números reais da rota São Paulo → Rio de Janeiro:

![Mockup do dashboard](dashboard-mockup.png)

## Para quem e para quê

| | |
|---|---|
| **Usuário** | Gestor de viagens corporativas (ver `01-plan.md`). |
| **Pergunta que o dashboard responde** | "Nesta rota, qual voo eu compro para o funcionário chegar no horário?" |
| **Ação esperada** | Escolher companhia, horário e aeroportos na hora da compra. |
| **Uso** | Consulta rápida, rota por rota. Precisa responder em menos de 10 segundos, sem rolar a página. |

## Estrutura (de cima para baixo, do mais importante ao detalhe)

| # | Bloco | Conteúdo | Por quê |
|---|---|---|---|
| 1 | **Título dinâmico** | Conclusão da rota escolhida: melhor combinação e sua pontualidade | Quem lê só o título já leva a resposta. |
| 2 | **Filtros (uma linha)** | Rota (com sentido), companhia, período, limite de 15 ou 30 min | Todos os filtros num lugar só, acima do que eles filtram. O limite de 30 min expõe a análise de sensibilidade. |
| 3 | **KPIs (4 cartões)** | Pontualidade da rota · melhor combinação · cancelamentos · atraso acima de 1 hora, cada um com a média das 10 rotas como referência | Número sem comparação não diz se é bom ou ruim. |
| 4 | **Gráfico de horário** | Pontualidade por faixa de partida, manhã cedo em destaque | Sustenta a H1. Faixas com menos de 100 voos ganham `*` e uma nota. |
| 5 | **Gráfico de companhia × aeroportos** | Pontualidade de cada combinação, a pior em destaque | Sustenta a H2 e a H3 na mesma tela. |
| 6 | **Tabela de recomendação** | 3 combinações para comprar e 2 para evitar, com voos e IC 95% | É a ação: o gestor copia a linha para a política de compra. |
| 7 | **Rodapé** | Fonte, definição de pontual, ressalva | Transparência sobre a métrica. |

## Regras visuais

- **Uma cor de destaque** (azul `#257de0`). O resto fica em cinza (`#c8c8c8`), e os textos em preto e cinza-escuro.
- **Título de cada gráfico = conclusão**, com número. A descrição vai no subtítulo.
- **Nomes e valores escritos nas barras**, sem legenda e sem eixo numérico.
- **Grade alinhada**: os cartões e os painéis têm a mesma largura e o mesmo espaçamento. O fundo é cinza-claro e os painéis são brancos.
- **Sem gráficos de pizza, 3D ou eixo duplo.**
- **Amostra pequena é sinalizada**: menos de 100 voos ganha `*` e uma nota de cautela, e a tabela de recomendação exige pelo menos 100 voos.

## Dados e cálculos

O dashboard lê **arquivos exportados dos marts** (Parquet), não o banco. Assim funciona no Streamlit Community Cloud sem Postgres. Os cálculos são os mesmos dos notebooks 03 e 04 (somar as contagens e só depois dividir), com uma diferença: o IC 95% usa Wilson (decisão 19). Por isso alguns ICs do mockup diferem do app na primeira casa decimal.
