"""Carrega os CSVs da base VRA (data/raw/vra/) na tabela raw.vra do PostgreSQL.

Uso:
    python pipeline/carga_raw.py

Camada raw = cópia fiel dos arquivos: todas as colunas como texto e com os nomes originais.
Tipos e nomes são tratados depois, na camada staging.

A carga é idempotente: para cada arquivo, apaga as linhas daquele arquivo e copia de novo,
dentro de uma transação. Rodar duas vezes dá o mesmo resultado; se falhar no meio, nada muda.
"""

import csv
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "data" / "raw" / "vra"
TABELA = "raw.vra"

# Colunas esperadas no CSV, na ordem (ver docs/dicionario-de-dados.md).
# Se a ANAC mudar o layout, o script para com erro em vez de carregar dados no lugar errado.
COLUNAS_CSV = [
    "Sigla ICAO Empresa Aérea",
    "Empresa Aérea",
    "Número Voo",
    "Código DI",
    "Código Tipo Linha",
    "Modelo Equipamento",
    "Número de Assentos",
    "Sigla ICAO Aeroporto Origem",
    "Descrição Aeroporto Origem",
    "Partida Prevista",
    "Partida Real",
    "Sigla ICAO Aeroporto Destino",
    "Descrição Aeroporto Destino",
    "Chegada Prevista",
    "Chegada Real",
    "Situação Voo",
    "Justificativa",
    "Referência",
    "Situação Partida",
    "Situação Chegada",
    "Codeshare",
]


def conectar() -> psycopg.Connection:
    load_dotenv(RAIZ / ".env")
    return psycopg.connect(
        host=os.environ["POSTGRES_HOST"],
        port=os.environ["POSTGRES_PORT"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def criar_tabela(conn: psycopg.Connection) -> None:
    colunas = ",\n    ".join(f'"{c}" text' for c in COLUNAS_CSV)
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABELA} (
            {colunas},
            arquivo      text        NOT NULL,
            carregado_em timestamptz NOT NULL DEFAULT now()
        )
    """)
    conn.commit()


def carregar_arquivo(conn: psycopg.Connection, caminho: Path) -> int:
    """Substitui as linhas de um arquivo na tabela; devolve quantas linhas foram copiadas."""
    lista_colunas = ", ".join(f'"{c}"' for c in COLUNAS_CSV) + ", arquivo"
    linhas = 0

    with caminho.open(encoding="utf-8-sig", newline="") as f, conn.transaction():
        leitor = csv.reader(f, delimiter=";")

        cabecalho = next(leitor)
        if cabecalho != COLUNAS_CSV:
            raise ValueError(f"{caminho.name}: cabeçalho diferente do esperado: {cabecalho}")

        conn.execute(f"DELETE FROM {TABELA} WHERE arquivo = %s", (caminho.name,))

        with conn.cursor().copy(f"COPY {TABELA} ({lista_colunas}) FROM STDIN") as copia:
            for numero, linha in enumerate(leitor, start=2):
                if len(linha) != len(COLUNAS_CSV):
                    raise ValueError(f"{caminho.name}, linha {numero}: {len(linha)} campos, esperado {len(COLUNAS_CSV)}")
                # campo vazio no CSV vira NULL no banco
                copia.write_row([valor if valor != "" else None for valor in linha] + [caminho.name])
                linhas += 1

    return linhas


def main() -> None:
    arquivos = sorted(PASTA_DADOS.glob("VRA_*.csv"))
    if not arquivos:
        raise SystemExit(f"Nenhum CSV em {PASTA_DADOS}. Rode antes: python pipeline/download_vra.py")

    with conectar() as conn:
        criar_tabela(conn)
        total = 0
        for caminho in arquivos:
            linhas = carregar_arquivo(conn, caminho)
            total += linhas
            print(f"  {caminho.name}: {linhas:>9,} linhas")

        no_banco = conn.execute(f"SELECT count(*) FROM {TABELA}").fetchone()[0]

    print(f"\nLidas dos arquivos: {total:,}  |  na tabela {TABELA}: {no_banco:,}")
    if total != no_banco:
        raise SystemExit("ATENÇÃO: total na tabela diferente do lido. Há arquivos antigos carregados?")


if __name__ == "__main__":
    main()
