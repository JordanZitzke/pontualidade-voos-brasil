-- Camada staging: mesma informação da raw.vra, com nomes padronizados e tipos corretos.
-- Nenhuma linha é removida ou corrigida aqui: isso é a limpeza (passo 8).
--
-- Idempotente: apaga e recria a tabela. Roda numa transação (pipeline/executar_sql.py),
-- então quem consulta nunca vê a tabela pela metade.
--
-- Horários: a ANAC informa tudo em horário de Brasília. Guardamos como timestamp sem fuso
-- (horário de Brasília) e fixamos a sessão em UTC para o to_timestamp não aplicar nenhum fuso.

SET TIME ZONE 'UTC';

CREATE SCHEMA IF NOT EXISTS staging;

DROP TABLE IF EXISTS staging.vra;

CREATE TABLE staging.vra AS
SELECT
    -- companhia e voo
    "Sigla ICAO Empresa Aérea"                                            AS empresa_icao,
    "Empresa Aérea"                                                       AS empresa_nome,
    "Número Voo"                                                          AS numero_voo,        -- texto: tem letras (ex.: Z0506) e zeros à esquerda
    "Código DI"                                                           AS codigo_di,
    "Código Tipo Linha"                                                   AS tipo_linha,
    "Modelo Equipamento"                                                  AS modelo_aeronave,
    "Número de Assentos"::integer                                         AS assentos,
    "Codeshare"                                                           AS codeshare,

    -- origem e destino
    "Sigla ICAO Aeroporto Origem"                                         AS origem_icao,
    "Descrição Aeroporto Origem"                                          AS origem_descricao,
    "Sigla ICAO Aeroporto Destino"                                        AS destino_icao,
    "Descrição Aeroporto Destino"                                         AS destino_descricao,

    -- horários (horário de Brasília)
    to_timestamp("Partida Prevista", 'DD/MM/YYYY HH24:MI')::timestamp     AS partida_prevista,
    to_timestamp("Partida Real",     'DD/MM/YYYY HH24:MI')::timestamp     AS partida_real,
    to_timestamp("Chegada Prevista", 'DD/MM/YYYY HH24:MI')::timestamp     AS chegada_prevista,
    to_timestamp("Chegada Real",     'DD/MM/YYYY HH24:MI')::timestamp     AS chegada_real,
    to_date(left("Referência", 10), 'DD/MM/YYYY')                         AS data_referencia,

    -- situação
    "Situação Voo"                                                        AS situacao_voo,
    "Situação Partida"                                                    AS situacao_partida_anac,
    "Situação Chegada"                                                    AS situacao_chegada_anac,

    -- rastreabilidade
    arquivo,
    carregado_em
    -- "Justificativa" fica de fora: 100% vazia em 2026 (ver docs/dicionario-de-dados.md)
FROM raw.vra;
