"""Baixa os arquivos mensais da base VRA (Voo Regular Ativo) da ANAC para data/raw/vra/.

Uso:
    python pipeline/download_vra.py                          # período padrão: jan a out/2026
    python pipeline/download_vra.py --inicio 2025-01 --fim 2025-03

O script é idempotente: se o arquivo local já tem o mesmo tamanho do arquivo no servidor,
ele não baixa de novo. Cada download é registrado em data/raw/vra/_manifesto.csv
(tamanho, hash SHA-256 e data), porque a ANAC republica arquivos antigos com correções.
"""

import argparse
import csv
import hashlib
import urllib.request
from datetime import date, datetime
from pathlib import Path

URL_BASE = "https://siros.anac.gov.br/siros/registros/diversos/vra"
PASTA_DESTINO = Path(__file__).resolve().parent.parent / "data" / "raw" / "vra"
MANIFESTO = PASTA_DESTINO / "_manifesto.csv"

# Período da análise: 2026, de janeiro a outubro (último mês publicado na coleta).
# Outros anos só com --inicio/--fim, para conferir correções (ver docs/decisoes.md).
INICIO_PADRAO = "2026-01"
FIM_PADRAO = "2026-10"

TIMEOUT_SEGUNDOS = 120
TAMANHO_BLOCO = 1024 * 1024  # 1 MiB


def meses_do_periodo(inicio: str, fim: str) -> list[date]:
    """Lista o primeiro dia de cada mês entre inicio e fim (AAAA-MM), inclusive."""
    atual = datetime.strptime(inicio, "%Y-%m").date()
    ultimo = datetime.strptime(fim, "%Y-%m").date()
    if atual > ultimo:
        raise ValueError(f"início ({inicio}) é depois do fim ({fim})")

    meses = []
    while atual <= ultimo:
        meses.append(atual)
        if atual.month == 12:
            atual = date(atual.year + 1, 1, 1)
        else:
            atual = date(atual.year, atual.month + 1, 1)
    return meses


def url_do_mes(mes: date) -> str:
    return f"{URL_BASE}/{mes.year}/VRA_{mes.year}_{mes.month:02d}.csv"


def tamanho_no_servidor(url: str) -> int:
    """Pergunta ao servidor o tamanho do arquivo (requisição HEAD), sem baixá-lo."""
    requisicao = urllib.request.Request(url, method="HEAD")
    with urllib.request.urlopen(requisicao, timeout=TIMEOUT_SEGUNDOS) as resposta:
        return int(resposta.headers["Content-Length"])


def baixar(url: str, destino: Path) -> str:
    """Baixa para um arquivo .part e só renomeia no fim; devolve o SHA-256.

    Se a conexão cair no meio, sobra um .part incompleto, nunca um .csv pela metade.
    """
    temporario = destino.with_suffix(".part")
    sha256 = hashlib.sha256()
    with urllib.request.urlopen(url, timeout=TIMEOUT_SEGUNDOS) as resposta, temporario.open("wb") as arquivo:
        while bloco := resposta.read(TAMANHO_BLOCO):
            arquivo.write(bloco)
            sha256.update(bloco)
    temporario.replace(destino)
    return sha256.hexdigest()


def registrar_no_manifesto(arquivo: str, url: str, tamanho: int, sha256: str) -> None:
    novo = not MANIFESTO.exists()
    with MANIFESTO.open("a", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        if novo:
            escritor.writerow(["arquivo", "url", "bytes", "sha256", "baixado_em"])
        escritor.writerow([arquivo, url, tamanho, sha256, datetime.now().isoformat(timespec="seconds")])


def main() -> None:
    parser = argparse.ArgumentParser(description="Baixa os CSVs mensais da base VRA da ANAC.")
    parser.add_argument("--inicio", default=INICIO_PADRAO, help="primeiro mês, AAAA-MM")
    parser.add_argument("--fim", default=FIM_PADRAO, help="último mês, AAAA-MM")
    args = parser.parse_args()

    PASTA_DESTINO.mkdir(parents=True, exist_ok=True)
    meses = meses_do_periodo(args.inicio, args.fim)
    print(f"Período: {args.inicio} a {args.fim} ({len(meses)} meses) -> {PASTA_DESTINO}")

    falhas = []
    for mes in meses:
        url = url_do_mes(mes)
        destino = PASTA_DESTINO / url.rsplit("/", 1)[-1]
        try:
            tamanho = tamanho_no_servidor(url)
            if destino.exists() and destino.stat().st_size == tamanho:
                print(f"  [ok]      {destino.name} já existe ({tamanho / 1e6:.1f} MB)")
                continue

            print(f"  [baixando] {destino.name} ({tamanho / 1e6:.1f} MB)...", flush=True)
            sha256 = baixar(url, destino)
            if destino.stat().st_size != tamanho:
                raise OSError("tamanho baixado diferente do informado pelo servidor")
            registrar_no_manifesto(destino.name, url, tamanho, sha256)
        except Exception as erro:  # segue para os outros meses e relata no fim
            print(f"  [ERRO]    {destino.name}: {erro}")
            falhas.append(destino.name)

    if falhas:
        raise SystemExit(f"\n{len(falhas)} arquivo(s) com erro: {', '.join(falhas)}. Rode de novo para tentar outra vez.")
    print("\nConcluído.")


if __name__ == "__main__":
    main()
