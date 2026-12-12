-- Limpeza: só os voos do escopo, sem duplicatas, com o atraso calculado e os casos suspeitos marcados.
-- Decisões 10 a 12 em docs/decisoes.md; funil de linhas em docs/qualidade-dos-dados.md.
--
-- Idempotente: apaga e recria a tabela.

DROP TABLE IF EXISTS staging.vra_limpa;

CREATE TABLE staging.vra_limpa AS
WITH escopo AS (
    SELECT *
    FROM staging.vra
    WHERE tipo_linha = 'N'   -- linha nacional (sem internacionais e cargueiros)      [decisão 10]
      AND codigo_di  = '0'   -- voo regular (sem extras, charter, fretamento, serviço) [decisão 10]
),
numerado AS (
    -- Um voo = empresa + número + origem + partida prevista.
    -- Se aparecer mais de uma vez, fica o registro com a partida real mais próxima da prevista [decisão 11].
    SELECT *,
        row_number() OVER (
            PARTITION BY empresa_icao, numero_voo, origem_icao, partida_prevista
            ORDER BY abs(extract(epoch FROM partida_real - partida_prevista)) NULLS LAST, arquivo
        ) AS ordem
    FROM escopo
)
SELECT
    empresa_icao,
    empresa_nome,
    numero_voo,
    modelo_aeronave,
    assentos,
    codeshare,
    origem_icao,
    origem_descricao,
    destino_icao,
    destino_descricao,
    partida_prevista,
    partida_real,
    chegada_prevista,
    chegada_real,
    data_referencia,
    situacao_voo,
    situacao_partida_anac,
    situacao_chegada_anac,

    -- atraso na chegada, em minutos (negativo = adiantado; vazio = cancelado)
    round(extract(epoch FROM chegada_real - chegada_prevista) / 60)::integer AS atraso_chegada_min,

    -- atraso implausível: mantido na base, mas marcado [decisão 12]
    coalesce(
        chegada_real - chegada_prevista > interval '12 hours'
        OR chegada_real - chegada_prevista < interval '-1 hour',
        false
    ) AS atraso_suspeito,

    arquivo,
    carregado_em
FROM numerado
WHERE ordem = 1;
