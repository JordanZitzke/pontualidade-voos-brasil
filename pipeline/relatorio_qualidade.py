"""Gera docs/qualidade-dos-dados.md com o funil de limpeza e os indicadores de qualidade.

Uso (depois de python pipeline/executar_sql.py):
    python pipeline/relatorio_qualidade.py

Os números vêm direto do banco, então o relatório sempre bate com a última execução do pipeline.
"""

from datetime import date

from banco import RAIZ, conectar

SAIDA = RAIZ / "docs" / "qualidade-dos-dados.md"

FUNIL = [
    ("Carregadas (staging.vra)", "SELECT count(*) FROM staging.vra",
     "Todas as linhas dos 10 arquivos (jan a out/2026)."),
    ("Linha nacional", "SELECT count(*) FROM staging.vra WHERE tipo_linha = 'N'",
     "Saem voos internacionais (I) e cargueiros (C, G). Decisão 10."),
    ("Voo regular", "SELECT count(*) FROM staging.vra WHERE tipo_linha = 'N' AND codigo_di = '0'",
     "Saem extras, charter, fretamento, serviço, retorno e inclusões de etapa. Decisão 10."),
    ("Sem duplicatas (staging.vra_limpa)", "SELECT count(*) FROM staging.vra_limpa",
     "Um registro por voo (empresa + número + origem + partida prevista). Decisão 11."),
]

INDICADORES = [
    ("Voos realizados", "SELECT count(*) FROM staging.vra_limpa WHERE situacao_voo = 'REALIZADO'"),
    ("Voos cancelados", "SELECT count(*) FROM staging.vra_limpa WHERE situacao_voo = 'CANCELADO'"),
    ("Realizados sem horário real de chegada", "SELECT count(*) FROM staging.vra_limpa WHERE situacao_voo = 'REALIZADO' AND chegada_real IS NULL"),
    ("Atraso suspeito: mais de 12 h atrasado ou mais de 1 h adiantado (mantidos, marcados)", "SELECT count(*) FROM staging.vra_limpa WHERE atraso_suspeito"),
    ("Voos com 0 assentos (mantidos: a métrica não usa assentos)", "SELECT count(*) FROM staging.vra_limpa WHERE assentos = 0"),
]


def br(n: int) -> str:
    """Formata 1234567 como 1.234.567."""
    return f"{n:,}".replace(",", ".")


def pct(x: float) -> str:
    """Formata 0.9876 como 98,8%."""
    return f"{x:.1%}".replace(".", ",")


def main() -> None:
    with conectar() as conn:
        contar = lambda sql: conn.execute(sql).fetchone()[0]
        funil = [(etapa, contar(sql), motivo) for etapa, sql, motivo in FUNIL]
        indicadores = [(nome, contar(sql)) for nome, sql in INDICADORES]

    inicial = funil[0][1]
    linhas = [
        "# Qualidade dos dados",
        "",
        f"Gerado por `pipeline/relatorio_qualidade.py` em {date.today():%d/%m/%Y}. Não editar à mão.",
        "",
        "## Funil de limpeza",
        "",
        "| Etapa | Linhas | Removidas | % do total | Motivo |",
        "|---|---:|---:|---:|---|",
    ]
    anterior = None
    for etapa, n, motivo in funil:
        removidas = "—" if anterior is None else br(anterior - n)
        linhas.append(f"| {etapa} | {br(n)} | {removidas} | {pct(n / inicial)} | {motivo} |")
        anterior = n

    linhas += ["", "## Indicadores da base limpa", "", "| Indicador | Linhas |", "|---|---:|"]
    linhas += [f"| {nome} | {br(n)} |" for nome, n in indicadores]
    linhas.append("")

    SAIDA.write_text("\n".join(linhas), encoding="utf-8")
    print(f"Relatório gravado em {SAIDA}")


if __name__ == "__main__":
    main()
