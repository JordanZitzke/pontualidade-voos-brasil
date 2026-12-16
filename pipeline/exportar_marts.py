"""Exporta o mart de pontualidade do PostgreSQL para Parquet, para o dashboard.

Uso:
    python pipeline/exportar_marts.py

Por que exportar em vez de o dashboard ler o banco:
- o Streamlit Community Cloud não tem acesso ao Postgres que roda no Docker local;
- o mart é pequeno (contagens agregadas), então cabe num arquivo versionado no Git;
- Parquet guarda os tipos (data, inteiro, texto) e é bem menor que CSV.

Idempotente: sobrescreve o arquivo a cada execução.
"""

import pandas as pd

from banco import RAIZ, conectar

SAIDA = RAIZ / "app" / "dados" / "pontualidade.parquet"


def main() -> None:
    with conectar() as conn:
        cur = conn.execute("SELECT * FROM marts.pontualidade ORDER BY mes, rota, empresa_icao, faixa_ordem")
        colunas = [c.name for c in cur.description]
        df = pd.DataFrame(cur.fetchall(), columns=colunas)

    df["mes"] = pd.to_datetime(df["mes"])
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)

    print(f"  {len(df):,} linhas, {df['voos_programados'].sum():,} voos programados")
    print(f"  {SAIDA.relative_to(RAIZ)} ({SAIDA.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
