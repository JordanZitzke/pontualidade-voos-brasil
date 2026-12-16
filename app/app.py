"""Dashboard: guia de compra de passagens pela pontualidade (passo 13).

Uso local:
    streamlit run app/app.py

Lê app/dados/pontualidade.parquet (gerado por pipeline/exportar_marts.py), não o banco.
Layout e regras em docs/dashboard.md. Cálculos iguais aos dos notebooks 03 e 04:
somar as contagens primeiro e só depois dividir.
"""

from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

DADOS = Path(__file__).parent / "dados" / "pontualidade.parquet"
DESTAQUE, CONTEXTO = "#257de0", "#c8c8c8"
NOMES = {"AZU": "Azul", "GLO": "Gol", "TAM": "LATAM"}
SIGLAS = {"Congonhas": "CGH", "Guarulhos": "GRU", "Santos Dumont": "SDU", "Galeão": "GIG"}
VOOS_MIN_POR_MES = 10  # combinação precisa de ~10 voos por mês para entrar na recomendação
FAIXA_MIN = 100        # faixa de horário com menos voos ganha "*" (amostra pequena)


def pct(v: float) -> str:
    return f"{v:.1%}".replace(".", ",")


def pp(v: float) -> str:
    """Diferença em pontos percentuais, com sinal e vírgula decimal."""
    return f"{v * 100:+.1f} p.p.".replace(".", ",", 1)


@st.cache_data
def carregar() -> pd.DataFrame:
    df = pd.read_parquet(DADOS)
    df["par"] = np.minimum(df["origem_capital"], df["destino_capital"]) + " – " + \
        np.maximum(df["origem_capital"], df["destino_capital"])
    top10 = df.groupby("par")["voos_programados"].sum().nlargest(10).index
    df = df[df["par"].isin(top10)].copy()
    df["companhia"] = df["empresa_icao"].map(NOMES).fillna(df["empresa_nome"])
    df["horario"] = df["faixa_horario"].str.extract(r"\((.*)\)")[0]
    return df


def taxas(df: pd.DataFrame, por, pontual: str) -> pd.DataFrame:
    """Soma as contagens no nível `por` e calcula pontualidade com IC 95% de Wilson.

    Wilson em vez da fórmula simples (p ± 1,96·√(p(1−p)/n)) dos notebooks: com amostra pequena e
    taxa perto de 100%, a fórmula simples dá intervalo de largura zero (10 de 10 voos → "100% a 100%")
    e a combinação iria para o topo da recomendação. Com n grande, os dois dão quase o mesmo.
    """
    z = 1.96
    g = df.groupby(por)[["voos_programados", pontual]].sum()
    n = g["voos_programados"]
    p = g["pontualidade"] = g[pontual] / n
    centro = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    meia = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    g["ic95_inf"], g["ic95_sup"] = centro - meia, centro + meia
    return g.reset_index()


def indicadores(df: pd.DataFrame, pontual: str) -> dict:
    s = df[["voos_programados", "voos_cancelados", pontual, "voos_atraso_60"]].sum()
    n = s["voos_programados"]
    return {"pont": s[pontual] / n, "canc": s["voos_cancelados"] / n, "a60": s["voos_atraso_60"] / n}


def barras(dados: pd.DataFrame, categoria: str, destaque: str) -> alt.Chart:
    """Barras horizontais: uma em destaque, valor escrito na ponta, tooltip com o n."""
    dados = dados.assign(cor=np.where(dados[categoria] == destaque, "destaque", "contexto"),
                         rotulo=dados["pontualidade"].map(lambda v: f"{v:.0%}"))
    base = alt.Chart(dados).encode(
        y=alt.Y(f"{categoria}:N", sort=None, title=None, axis=alt.Axis(labelLimit=260, ticks=False, domain=False)),
        x=alt.X("pontualidade:Q", axis=None, scale=alt.Scale(domain=[0, 1.08])),
        tooltip=[alt.Tooltip(f"{categoria}:N", title=" "),
                 alt.Tooltip("pontualidade:Q", title="Pontualidade", format=".1%"),
                 alt.Tooltip("voos_programados:Q", title="Voos programados", format=",")],
    )
    cores = alt.Color("cor:N", scale=alt.Scale(domain=["destaque", "contexto"], range=[DESTAQUE, CONTEXTO]),
                      legend=None)
    return (base.mark_bar(cornerRadiusEnd=4, height=22).encode(color=cores)
            + base.mark_text(align="left", dx=4).encode(text="rotulo:N")
            ).properties(height=40 * len(dados)).configure_view(stroke=None)


st.set_page_config(page_title="Pontualidade dos voos — guia de compra", page_icon="✈️", layout="wide")
df = carregar()

# ---------- Filtros (uma linha, acima de tudo o que filtram) ----------
st.caption("Pontualidade dos voos domésticos — guia de compra para viagens corporativas")
titulo = st.empty()
rotas = sorted(df["rota"].unique())
meses = sorted(df["mes"].unique())
c1, c2, c3, c4 = st.columns([2.2, 1.2, 2, 1.3])
rota = c1.selectbox("Rota", rotas, index=rotas.index("São Paulo → Rio de Janeiro"))
cia = c2.selectbox("Companhia", ["Todas", *sorted(df["companhia"].unique())])
ini, fim = c3.select_slider("Período", options=meses, value=(meses[0], meses[-1]),
                            format_func=lambda m: pd.Timestamp(m).strftime("%m/%Y"))
limite = c4.radio("Pontual até", ["15 min", "30 min"], horizontal=True,
                  help="15 min é a métrica principal; 30 min é a classificação da ANAC (análise de sensibilidade).")
pontual = "voos_pontuais" if limite == "15 min" else "voos_pontuais_30"

periodo = df[(df["mes"] >= ini) & (df["mes"] <= fim)]
todas = periodo if cia == "Todas" else periodo[periodo["companhia"] == cia]
sel = todas[todas["rota"] == rota]
n_meses = periodo["mes"].nunique()
if sel.empty:
    st.warning("Não há voos para essa combinação de filtros.")
    st.stop()

# ---------- Recomendação (calculada antes, porque alimenta título e KPI) ----------
comb = taxas(sel, ["companhia", "horario", "origem_aeroporto", "destino_aeroporto"], pontual)
comb = comb[comb["voos_programados"] >= VOOS_MIN_POR_MES * n_meses].sort_values("ic95_inf", ascending=False)
melhor = comb.iloc[0] if len(comb) else None
desc = (lambda r: f"{r['companhia']} · {r['horario']} · {r['origem_aeroporto']} → {r['destino_aeroporto']}")

if melhor is not None:
    titulo.title(f"{rota}: {desc(melhor)} chega no horário em {melhor['pontualidade']:.0%} dos voos")
else:
    titulo.title(f"{rota}: poucos voos no período para recomendar uma combinação")

# ---------- KPIs com referência ----------
k_rota, k_ref = indicadores(sel, pontual), indicadores(todas, pontual)
k1, k2, k3, k4 = st.columns(4)
ref = "vs. média das 10 rotas"
k1.metric("Pontualidade da rota", pct(k_rota["pont"]), f"{pp(k_rota['pont'] - k_ref['pont'])} {ref}",
          border=True)
if melhor is not None:
    k2.metric("Melhor combinação", pct(melhor["pontualidade"]), desc(melhor), delta_color="off", delta_arrow="off",
              border=True)
else:
    k2.metric("Melhor combinação", "—", border=True)
k3.metric("Cancelamentos", pct(k_rota["canc"]), f"{pp(k_rota['canc'] - k_ref['canc'])} {ref}",
          delta_color="inverse", border=True)
k4.metric("Atraso acima de 1 hora", pct(k_rota["a60"]), f"{pp(k_rota['a60'] - k_ref['a60'])} {ref}",
          delta_color="inverse", border=True)

# ---------- Gráficos ----------
g1, g2 = st.columns(2)
with g1, st.container(border=True):
    fx = taxas(sel, ["faixa_ordem", "faixa_horario"], pontual).sort_values("faixa_ordem")
    fx["faixa"] = np.where(fx["voos_programados"] < FAIXA_MIN, fx["faixa_horario"] + "*", fx["faixa_horario"])
    confiaveis = fx[fx["voos_programados"] >= FAIXA_MIN]
    if len(confiaveis) >= 2:
        top = confiaveis.loc[confiaveis["pontualidade"].idxmax()]
        fundo = confiaveis.loc[confiaveis["pontualidade"].idxmin()]
        st.subheader(f"{top['faixa_horario'].split(' (')[0]}: {top['pontualidade']:.0%} chegam no horário; "
                     f"{fundo['faixa_horario'].split(' (')[0].lower()}: {fundo['pontualidade']:.0%}")
        destaque_fx = top["faixa"]
    else:
        st.subheader("Pontualidade por horário de partida")
        destaque_fx = None
    st.caption(f"% de voos que chegam até {limite} do previsto, por horário de partida")
    st.altair_chart(barras(fx, "faixa", destaque_fx), width="stretch")
    if (fx["voos_programados"] < FAIXA_MIN).any():
        st.caption(f"\\* menos de {FAIXA_MIN} voos no período: interpretar com cautela")

with g2, st.container(border=True):
    ca = taxas(sel, ["companhia", "origem_aeroporto", "destino_aeroporto"], pontual)
    ca = ca[ca["voos_programados"] >= FAIXA_MIN].sort_values("pontualidade", ascending=False)
    ca["combinacao"] = (ca["companhia"] + " · " + ca["origem_aeroporto"].map(lambda a: SIGLAS.get(a, a))
                        + " → " + ca["destino_aeroporto"].map(lambda a: SIGLAS.get(a, a)))
    if len(ca) >= 2:
        pior = ca.iloc[-1]
        st.subheader(f"{pior['combinacao']} é a pior opção: {pior['pontualidade']:.0%}")
    else:
        st.subheader("Pontualidade por companhia e aeroportos")
    st.caption(f"% de voos que chegam até {limite} do previsto, por companhia e aeroportos "
               f"(combinações com pelo menos {FAIXA_MIN} voos)")
    if len(ca):
        st.altair_chart(barras(ca, "combinacao", pior["combinacao"] if len(ca) >= 2 else None), width="stretch")
    else:
        st.info("Nenhuma combinação com voos suficientes no período.")
    st.caption("CGH = Congonhas · GRU = Guarulhos · SDU = Santos Dumont · GIG = Galeão")

# ---------- Tabela de recomendação ----------
with st.container(border=True):
    st.subheader("Recomendação de compra para a rota")
    st.caption(f"Combinações com pelo menos {VOOS_MIN_POR_MES * n_meses} voos no período "
               f"({VOOS_MIN_POR_MES} por mês), ordenadas pelo limite inferior do IC 95%: as mais confiáveis primeiro")
    if len(comb) >= 2:
        tabela = pd.concat([comb.head(3).assign(acao="✔ Comprar"),
                            comb.tail(2).iloc[::-1].assign(acao="✖ Evitar")]).drop_duplicates(
            subset=["companhia", "horario", "origem_aeroporto", "destino_aeroporto"])
        tabela["ic"] = tabela["ic95_inf"].map(pct) + " – " + tabela["ic95_sup"].map(pct)
        tabela["trecho"] = tabela["origem_aeroporto"] + " → " + tabela["destino_aeroporto"]
        st.dataframe(
            tabela[["acao", "companhia", "horario", "trecho", "voos_programados", "pontualidade", "ic"]],
            hide_index=True, width="stretch",
            column_config={
                "acao": " ", "companhia": "Companhia", "horario": "Horário", "trecho": "Origem → destino",
                "voos_programados": st.column_config.NumberColumn("Voos", format="localized"),
                "pontualidade": st.column_config.NumberColumn("Pontualidade", format="percent"),
                "ic": "IC 95%",
            })
    else:
        st.info("Poucos voos no período selecionado para recomendar. Amplie o período.")

st.caption(f"Fonte: ANAC — Voo Regular Ativo (VRA), jan–out/2026 · Pontual = chegada até {limite} do previsto; "
           "cancelado conta como não pontual · 10 rotas entre capitais com mais voos · "
           "Os dados mostram o que aconteceu, não garantem o futuro.")
