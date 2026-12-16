# Registro de decisões

Cada decisão importante do projeto: o que foi escolhido, as alternativas e o motivo.

| # | Data | Decisão | Alternativas | Motivo |
|---|---|---|---|---|
| 1 | 2026-12-09 | Decisor: gestor de viagens corporativas | Operações de aeroporto; planejamento de malha de companhia aérea | Problema fácil de entender e recomendação concreta (qual voo comprar) |
| 2 | 2026-12-10 | Atraso medido na **chegada** | Atraso na partida | O custo para o viajante é chegar tarde; o voo pode recuperar tempo no ar |
| 3 | 2026-12-10 | Limite de pontualidade: **15 min** | 30 min; 60 min | Padrão internacional (*on-time performance*), comparável com outros estudos |
| 4 | 2026-12-10 | Cancelamentos: **análise de sensibilidade** (com e sem) | Excluir; incluir como não pontual | Excluir pode gerar viés de seleção (companhia que cancela muito parecer pontual); a escolha final depende de o ranking mudar ou não |
| 5 | 2026-12-10 | Período: **24 meses** | 12 meses; 5 anos | Duas vezes cada estação do ano, sem misturar cenários muito antigos. **Substituída pela #8.** |
| 6 | 2026-12-10 | Banco: **PostgreSQL** (Docker) | DuckDB; SQLite | Muito pedido em vagas; roda igual no Linux e no Windows; conecta no Power BI |
| 7 | 2026-12-10 | Dashboard: **Streamlit** (depois, versão em Power BI) | Looker Studio; só Power BI | Mesmo código no Linux e no Windows; publicação gratuita com link público |
| 8 | 2026-12-12 | Período: **jan a out/2026** (10 meses; outubro é o último mês publicado na coleta). Outros anos só para conferir correções em dados de 2026 | 24 meses (nov/2024 a out/2026); 2025 completo | Retrato mais atual da malha das companhias. Custo: cada mês aparece uma vez (não separa sazonalidade de efeito do ano) e nov–dez ficam de fora |
| 9 | 2026-12-12 | Guardar **manifesto** (tamanho, SHA-256, data) de cada arquivo baixado | Só baixar | A ANAC republica meses antigos com correções; o manifesto mostra qual versão foi analisada |
| 10 | 2026-12-12 | Escopo: **linha nacional (`N`) e voo regular (DI `0`)** | Incluir voos extras (DI `1` e `2`) | O gestor compra voos regulares; a maioria dos outros DIs não tem horário previsto, então não dá para medir atraso |
| 11 | 2026-12-12 | Duplicatas: **um registro por voo** (empresa + número + origem + partida prevista); fica o de partida real mais próxima da prevista | Manter só a primeira linha; excluir todos os repetidos | Resolve as cópias exatas e o caso conflitante (AZU 4484 em 05/01, com uma partida 18 h antes do previsto) |
| 12 | 2026-12-12 | Atrasos extremos (> 12 h atrasado ou > 1 h adiantado): **manter e marcar** (`atraso_suspeito`) | Excluir; limitar (*cap*) | A métrica é binária (≤ 15 min), então um valor extremo conta como um voo atrasado e não distorce a taxa |
| 13 | 2026-12-12 | Rota = **par de capitais**, via tabela de-para aeroporto → capital (`15_aeroportos_capitais.sql`); **Viracopos fica de fora** | Usar a cidade da descrição da ANAC; contar Viracopos como São Paulo | A ANAC informa o município do aeroporto (Guarulhos, Confins...), não a capital atendida; Campinas não é capital e fica a ~95 km de São Paulo |
| 14 | 2026-12-12 | Rota **com sentido** (São Paulo → Rio ≠ Rio → São Paulo) no mart | Rota sem sentido (par de cidades) | O gestor compra ida e volta separadamente; horários e pontualidade podem diferir em cada sentido |
| 15 | 2026-12-12 | Faixas pela **partida prevista**: madrugada (0–6h), manhã cedo (6–9h), manhã (9–12h), tarde (12–18h), noite (18–24h) | 3 faixas (antes das 12h, 12–18h, depois das 18h) | Separa o primeiro voo do dia, como pede a H1 ("antes das 9h") |
| 16 | 2026-12-12 | Limite de **30 min** como **análise de sensibilidade**; 15 min continua sendo a métrica principal | Manter só 15 min; trocar para 30 min (classificação da ANAC) | Verificar se o ranking muda com o limite; decidido antes de ver o ranking das companhias, para não escolher o limite pelo resultado |
| 17 | 2026-12-15 | Dashboard lê **Parquet exportado do mart** (`pipeline/exportar_marts.py` → `app/dados/`), versionado no Git | Ler o Postgres direto; CSV | O Streamlit Community Cloud não acessa o Postgres local; o mart tem ~130 KB; Parquet guarda os tipos |
| 18 | 2026-12-15 | Recomendação = combinação companhia × horário × aeroportos com **≥ 10 voos por mês do período**, ordenada pelo **limite inferior do IC 95%** | Maior taxa; sem mínimo de voos | Evita premiar combinações com poucos voos que tiveram sorte (maldição do vencedor) |
| 19 | 2026-12-15 | No dashboard, IC 95% de **Wilson** | Fórmula simples (p ± 1,96·√(p(1−p)/n)), usada nos notebooks | Com poucos voos e taxa perto de 100%, a fórmula simples dá intervalo de largura zero; com n grande, os dois coincidem |
