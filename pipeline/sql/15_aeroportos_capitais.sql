-- Tabela de referência (de-para): aeroporto -> capital que ele atende.
-- Necessária porque a ANAC informa a cidade onde o aeroporto fica, não a capital atendida
-- (ex.: Guarulhos, Confins, São José dos Pinhais, Rio Largo, Santa Rita, Várzea Grande).
--
-- Entram os aeroportos das 27 capitais com voo regular nacional em jan–out/2026.
-- Viracopos (SBKP, Campinas) fica de fora: Campinas não é capital (decisão 13).
--
-- Idempotente: apaga e recria a tabela.

DROP TABLE IF EXISTS staging.aeroportos_capitais;

CREATE TABLE staging.aeroportos_capitais (
    aeroporto_icao text PRIMARY KEY,
    aeroporto      text NOT NULL,
    capital        text NOT NULL,
    uf             char(2) NOT NULL
);

INSERT INTO staging.aeroportos_capitais (aeroporto_icao, aeroporto, capital, uf) VALUES
    ('SBRB', 'Rio Branco',                  'Rio Branco',      'AC'),
    ('SBMO', 'Maceió (Zumbi dos Palmares)', 'Maceió',          'AL'),
    ('SBMQ', 'Macapá',                      'Macapá',          'AP'),
    ('SBEG', 'Manaus (Eduardo Gomes)',      'Manaus',          'AM'),
    ('SBSV', 'Salvador',                    'Salvador',        'BA'),
    ('SBFZ', 'Fortaleza',                   'Fortaleza',       'CE'),
    ('SBBR', 'Brasília',                    'Brasília',        'DF'),
    ('SBVT', 'Vitória',                     'Vitória',         'ES'),
    ('SBGO', 'Goiânia',                     'Goiânia',         'GO'),
    ('SBSL', 'São Luís',                    'São Luís',        'MA'),
    ('SBCY', 'Cuiabá (Marechal Rondon)',    'Cuiabá',          'MT'),
    ('SBCG', 'Campo Grande',                'Campo Grande',    'MS'),
    ('SBCF', 'Confins',                     'Belo Horizonte',  'MG'),
    ('SBBE', 'Belém',                       'Belém',           'PA'),
    ('SBJP', 'João Pessoa (Castro Pinto)',  'João Pessoa',     'PB'),
    ('SBCT', 'Curitiba (Afonso Pena)',      'Curitiba',        'PR'),
    ('SBRF', 'Recife',                      'Recife',          'PE'),
    ('SBTE', 'Teresina',                    'Teresina',        'PI'),
    ('SBGL', 'Galeão',                      'Rio de Janeiro',  'RJ'),
    ('SBRJ', 'Santos Dumont',               'Rio de Janeiro',  'RJ'),
    ('SBSG', 'Natal (São Gonçalo)',         'Natal',           'RN'),
    ('SBPA', 'Porto Alegre',                'Porto Alegre',    'RS'),
    ('SBPV', 'Porto Velho',                 'Porto Velho',     'RO'),
    ('SBBV', 'Boa Vista',                   'Boa Vista',       'RR'),
    ('SBFL', 'Florianópolis',               'Florianópolis',   'SC'),
    ('SBSP', 'Congonhas',                   'São Paulo',       'SP'),
    ('SBGR', 'Guarulhos',                   'São Paulo',       'SP'),
    ('SBAR', 'Aracaju',                     'Aracaju',         'SE'),
    ('SBPJ', 'Palmas',                      'Palmas',          'TO');
