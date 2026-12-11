# Registro de decisões

Cada decisão importante do projeto: o que foi escolhido, as alternativas e o motivo.

| # | Data | Decisão | Alternativas | Motivo |
|---|---|---|---|---|
| 1 | 2026-12-09 | Decisor: gestor de viagens corporativas | Operações de aeroporto; planejamento de malha de companhia aérea | Problema fácil de entender e recomendação concreta (qual voo comprar) |
| 2 | 2026-12-10 | Atraso medido na **chegada** | Atraso na partida | O custo para o viajante é chegar tarde; o voo pode recuperar tempo no ar |
| 3 | 2026-12-10 | Limite de pontualidade: **15 min** | 30 min; 60 min | Padrão internacional (*on-time performance*), comparável com outros estudos |
| 4 | 2026-12-10 | Cancelamentos: **análise de sensibilidade** (com e sem) | Excluir; incluir como não pontual | Excluir pode gerar viés de seleção (companhia que cancela muito parecer pontual); a escolha final depende de o ranking mudar ou não |
| 5 | 2026-12-10 | Período: **24 meses** | 12 meses; 5 anos | Duas vezes cada estação do ano, sem misturar cenários muito antigos |
| 6 | 2026-12-10 | Banco: **PostgreSQL** (Docker) | DuckDB; SQLite | Muito pedido em vagas; roda igual no Linux e no Windows; conecta no Power BI |
| 7 | 2026-12-10 | Dashboard: **Streamlit** (depois, versão em Power BI) | Looker Studio; só Power BI | Mesmo código no Linux e no Windows; publicação gratuita com link público |
