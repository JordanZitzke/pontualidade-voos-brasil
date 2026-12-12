"""Executa os arquivos .sql de pipeline/sql/ no PostgreSQL, em ordem alfabética.

Uso:
    python pipeline/executar_sql.py                 # todos os arquivos
    python pipeline/executar_sql.py 10_staging      # só os que começam com "10_staging"

Os arquivos são numerados (10_, 20_, ...) para a ordem alfabética ser a ordem de execução.
Cada arquivo roda numa transação: se der erro, nada daquele arquivo é aplicado.
"""

import sys
import time

from banco import RAIZ, conectar

PASTA_SQL = RAIZ / "pipeline" / "sql"


def main() -> None:
    prefixo = sys.argv[1] if len(sys.argv) > 1 else ""
    arquivos = sorted(PASTA_SQL.glob(f"{prefixo}*.sql"))
    if not arquivos:
        raise SystemExit(f"Nenhum .sql começando com '{prefixo}' em {PASTA_SQL}")

    with conectar() as conn:
        for arquivo in arquivos:
            inicio = time.perf_counter()
            with conn.transaction():
                conn.execute(arquivo.read_text(encoding="utf-8"))
            print(f"  {arquivo.name}: ok ({time.perf_counter() - inicio:.1f} s)")


if __name__ == "__main__":
    main()
