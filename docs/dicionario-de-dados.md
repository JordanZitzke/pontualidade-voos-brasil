# Dicionário de dados — VRA (Voo Regular Ativo)

**Fonte:** ANAC, base VRA, um CSV por mês ([metadados](https://www.gov.br/anac/pt-br/acesso-a-informacao/dados-abertos/areas-de-atuacao/voos-e-operacoes-aereas/voo-regular-ativo-vra/62-voo-regular-ativo-vra)).
**Recorte inspecionado:** `VRA_2026_01.csv` a `VRA_2026_10.csv` — **852.373 linhas, 21 colunas**.
**Formato:** UTF-8, separador `;`, fim de linha CRLF, datas `DD/MM/AAAA HH:MM`.
**Granularidade:** uma linha = **uma etapa de voo** (um trecho origem → destino) de uma companhia, num dia.
**Fuso horário:** todas as datas e horas estão em **horário de Brasília**, inclusive em aeroportos com outro fuso (ex.: Manaus).

Fontes das descrições: metadados da ANAC (colunas) e [IAC 1504](https://pergamum.anac.gov.br/pergamum/vinculos/IAC1504.pdf), item 5, p. 5 (códigos DI e Tipo Linha). Contagens e percentuais: inspeção em `notebooks/01-inspecao-dados-brutos.ipynb`.

## Colunas

| # | Coluna | Descrição | Exemplo | Vazios |
|---|---|---|---|---|
| 1 | Sigla ICAO Empresa Aérea | Designador ICAO da companhia (120 valores distintos) | `TAP` | 0 |
| 2 | Empresa Aérea | Nome da companhia | `AMERICAN AIRLINES, INC.` | 0 |
| 3 | Número Voo | Numeração do voo. **Texto**: tem zeros à esquerda (9.340 valores distintos) | `0904` | 0 |
| 4 | Código DI | Dígito Identificador: tipo de voo (tabela abaixo) | `0` | 0 |
| 5 | Código Tipo Linha | Natureza da linha (tabela abaixo) | `N` | 0 |
| 6 | Modelo Equipamento | Modelo da aeronave, padrão ICAO (55 valores distintos) | `B772` | 0 |
| 7 | Número de Assentos | Assentos da aeronave (0 a 515) | `288` | 0 (mas 38.436 linhas com **0**) |
| 8 | Sigla ICAO Aeroporto Origem | Código ICAO do aeroporto de origem (371 distintos) | `SBGL` | 0 |
| 9 | Descrição Aeroporto Origem | Nome, cidade, UF e país do aeroporto de origem | `GUARULHOS - GOVERNADOR ANDRÉ FRANCO MONTORO - GUARULHOS - SP - BRASIL` | 0 |
| 10 | Partida Prevista | Data e hora da partida prevista, informada pela companhia | `01/10/2026 22:10` | 24.189 (2,84%) |
| 11 | Partida Real | Data e hora da partida realizada, informada pela companhia | `01/10/2026 21:58` | 26.591 (3,12%) |
| 12 | Sigla ICAO Aeroporto Destino | Código ICAO do aeroporto de destino | `KMIA` | 0 |
| 13 | Descrição Aeroporto Destino | Nome, cidade, UF e país do aeroporto de destino | `MIAMI INTERNATIONAL AIRPORT - MIAMI, FLORIDA - ESTADOS UNIDOS DA AMÉRICA` | 0 |
| 14 | Chegada Prevista | Data e hora da chegada prevista | `02/10/2026 06:45` | 24.189 (2,84%) |
| 15 | Chegada Real | Data e hora da chegada realizada | `02/10/2026 06:33` | 26.591 (3,12%) |
| 16 | Situação Voo | `REALIZADO` (825.782) ou `CANCELADO` (26.591). A ANAC prevê "não informado", mas não aparece em 2026 | `REALIZADO` | 0 |
| 17 | Justificativa | Motivo de atraso ou cancelamento. **Deixou de ser exigido em abril de 2020** (revogação da IAC 1504) | — | **100%** |
| 18 | Referência | Data de operação da etapa (304 valores = os 304 dias de jan a out/2026). Formato `DD/MM/AAAA 00:00:00` | `01/10/2026 00:00:00` | 0 |
| 19 | Situação Partida | Categoria da ANAC para a partida (ver "Categorias de pontualidade da ANAC") | `Pontual` | 50.780 (5,96%) |
| 20 | Situação Chegada | Categoria da ANAC para a chegada | `Antecipado` | 50.780 (5,96%) |
| 21 | Codeshare | Outros códigos de voo (companhia/número) vendidos para a mesma etapa | `AZU/7800, GLO/6804` | 439.988 (51,62%) |

## Códigos

**Código Tipo Linha** (IAC 1504, "Natureza da Linha")

| Código | Significado | Linhas |
|---|---|---|
| N | Nacional | 675.179 |
| I | Internacional | 146.643 |
| G | Cargueiro Internacional | 18.954 |
| C | Cargueiro Doméstico | 11.597 |

A IAC 1504 também define R (Regional), E (Especial), L (Rede Postal) e H (Sub-Regional), ausentes em 2026.

**Código DI** (IAC 1504, "Dígito Identificador do Voo")

| Código | Significado | Linhas |
|---|---|---|
| 0 | Voo Regular | 820.328 |
| 1 | Voo Extra com HOTRAN | 5.856 |
| 4 | Inclusão de etapa em voo previsto em HOTRAN (pouso técnico, alteração de destino, pouso extra) | 5.293 |
| 2 | Voo Extra sem HOTRAN | 4.853 |
| 6 | Voo de Serviço | 4.820 |
| 9 | Voo Charter | 4.413 |
| 3 | Voo de Retorno | 3.212 |
| 7 | Voo de Fretamento | 2.961 |
| D | **Não documentado** pela ANAC (nem na IAC 1504 nem nos metadados) | 487 |
| E | **Não documentado** pela ANAC | 150 |

HOTRAN = Horário de Transporte, o registro dos voos regulares aprovados pela ANAC.

## Categorias de pontualidade da ANAC

`Situação Chegada` (e `Partida`) é calculada pela ANAC a partir de *real − prevista*. Faixas observadas nos dados (mínimo e máximo de *chegada real − chegada prevista* em cada categoria; as bordas se sobrepõem em 1 min, provavelmente porque a ANAC calcula com segundos que o arquivo não mostra):

| Categoria | Atraso na chegada (min) | Linhas |
|---|---|---|
| Antecipado | < 0 | 464.604 |
| Pontual | 0 a 31 | 261.055 |
| Atraso 30-60 | 31 a 61 | 44.732 |
| Atraso 60-120 | 61 a 121 | 19.772 |
| Atraso 120-240 | 121 a 241 | 7.784 |
| Atraso > 240 | ≥ 241 | 3.646 |

**Consequência para o projeto:** o "Pontual" da ANAC vai até **30 min**; o projeto usa **15 min** (decisão 3). Por isso a pontualidade será **calculada a partir das colunas de horário**, não lida desta coluna.

## Padrões de valores vazios

| Vazio em | Quando acontece | Verificação |
|---|---|---|
| Partida Real, Chegada Real | **Voo cancelado** | As 26.591 linhas vazias são exatamente as 26.591 com `CANCELADO` |
| Partida Prevista, Chegada Prevista | **Voo realizado sem previsão**: etapas não planejadas | Todas as 24.189 são `REALIZADO`, com `Código DI` ≠ 0 (extras, inclusões de etapa, serviço) |
| Situação Partida, Situação Chegada | Falta o horário previsto **ou** o real | 24.189 + 26.591 = 50.780 |

## Achados para a limpeza (passo 8)

- **15 linhas duplicadas** (todas as colunas iguais).
- **Atrasos extremos:** chegada até 44.854 min (~31 dias) depois da prevista e até 4.348 min (~3 dias) antes. Provável erro de digitação de data.
- **38.436 linhas com 0 assentos.**
- **204 linhas com partida prevista no mês seguinte ao do arquivo** (ex.: 01/02/2026 em `VRA_2026_01.csv`). Verificar se o mesmo voo aparece nos dois arquivos.
- **5 partidas reais em 31/12/2025** — voos de 01/01/2026 que saíram adiantados antes da meia-noite. Esperado, não é erro.
- **Códigos DI `D` e `E`** (637 linhas, 0,07%) sem definição oficial.
