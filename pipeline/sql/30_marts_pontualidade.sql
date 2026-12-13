-- Mart de pontualidade: tabela final consumida pelos testes de hipótese e pelo dashboard.
--
-- Granularidade (uma linha por): mês × rota com sentido (capital → capital) × aeroporto de origem
-- × aeroporto de destino × companhia × faixa de horário da partida prevista.
--
-- Guarda CONTAGENS, não percentuais: taxas são calculadas somando numerador e denominador
-- no nível desejado (média de percentuais dá resultado errado quando os grupos têm tamanhos diferentes).
--
-- Regras de negócio (docs/decisoes.md):
--   pontual         = chegou com atraso <= 15 min                      [decisão 3]
--   pontual_30      = atraso <= 30 min, só para sensibilidade           [decisão 16]
--   rota            = par de capitais com sentido (ida ≠ volta)        [decisões 13 e 14]
--   faixa de horário = pela partida prevista, horário de Brasília      [decisão 15]
--
-- Idempotente: apaga e recria a tabela.

CREATE SCHEMA IF NOT EXISTS marts;

DROP TABLE IF EXISTS marts.pontualidade;

CREATE TABLE marts.pontualidade AS
WITH voos AS (
    SELECT
        date_trunc('month', v.partida_prevista)::date               AS mes,
        o.capital || ' → ' || d.capital                              AS rota,
        o.capital                                                    AS origem_capital,
        d.capital                                                    AS destino_capital,
        v.origem_icao,
        o.aeroporto                                                  AS origem_aeroporto,
        v.destino_icao,
        d.aeroporto                                                  AS destino_aeroporto,
        v.empresa_icao,
        v.empresa_nome,
        CASE
            WHEN extract(hour FROM v.partida_prevista) <  6 THEN 1
            WHEN extract(hour FROM v.partida_prevista) <  9 THEN 2
            WHEN extract(hour FROM v.partida_prevista) < 12 THEN 3
            WHEN extract(hour FROM v.partida_prevista) < 18 THEN 4
            ELSE 5
        END                                                          AS faixa_ordem,
        v.situacao_voo,
        v.atraso_chegada_min,
        v.atraso_suspeito
    FROM staging.vra_limpa v
    JOIN staging.aeroportos_capitais o ON o.aeroporto_icao = v.origem_icao
    JOIN staging.aeroportos_capitais d ON d.aeroporto_icao = v.destino_icao
)
SELECT
    mes,
    rota,
    origem_capital,
    destino_capital,
    origem_icao,
    origem_aeroporto,
    destino_icao,
    destino_aeroporto,
    empresa_icao,
    empresa_nome,
    faixa_ordem,
    CASE faixa_ordem
        WHEN 1 THEN 'Madrugada (0h–6h)'
        WHEN 2 THEN 'Manhã cedo (6h–9h)'
        WHEN 3 THEN 'Manhã (9h–12h)'
        WHEN 4 THEN 'Tarde (12h–18h)'
        ELSE        'Noite (18h–24h)'
    END                                                              AS faixa_horario,

    count(*)                                                         AS voos_programados,
    count(*) FILTER (WHERE situacao_voo = 'REALIZADO')               AS voos_realizados,
    count(*) FILTER (WHERE situacao_voo = 'CANCELADO')               AS voos_cancelados,
    count(*) FILTER (WHERE atraso_chegada_min <= 15)                 AS voos_pontuais,
    count(*) FILTER (WHERE atraso_chegada_min <= 30)                 AS voos_pontuais_30,
    count(*) FILTER (WHERE atraso_chegada_min > 60)                  AS voos_atraso_60,
    count(*) FILTER (WHERE atraso_suspeito)                          AS voos_atraso_suspeito
FROM voos
GROUP BY mes, rota, origem_capital, destino_capital, origem_icao, origem_aeroporto,
         destino_icao, destino_aeroporto, empresa_icao, empresa_nome, faixa_ordem;
