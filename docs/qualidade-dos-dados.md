# Qualidade dos dados

Gerado por `pipeline/relatorio_qualidade.py` em 12/12/2026. Não editar à mão.

## Funil de limpeza

| Etapa | Linhas | Removidas | % do total | Motivo |
|---|---:|---:|---:|---|
| Carregadas (staging.vra) | 852.373 | — | 100,0% | Todas as linhas dos 10 arquivos (jan a out/2026). |
| Linha nacional | 675.179 | 177.194 | 79,2% | Saem voos internacionais (I) e cargueiros (C, G). Decisão 10. |
| Voo regular | 657.926 | 17.253 | 77,2% | Saem extras, charter, fretamento, serviço, retorno e inclusões de etapa. Decisão 10. |
| Sem duplicatas (staging.vra_limpa) | 657.919 | 7 | 77,2% | Um registro por voo (empresa + número + origem + partida prevista). Decisão 11. |

## Indicadores da base limpa

| Indicador | Linhas |
|---|---:|
| Voos realizados | 646.126 |
| Voos cancelados | 11.793 |
| Realizados sem horário real de chegada | 0 |
| Atraso suspeito: mais de 12 h atrasado ou mais de 1 h adiantado (mantidos, marcados) | 104 |
| Voos com 0 assentos (mantidos: a métrica não usa assentos) | 1 |
