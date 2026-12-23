"""Métricas de negócio: uma função por pergunta, sempre sobre pedidos concluídos
(exceto a taxa de cancelamento, que usa todos os pedidos como denominador).

Regra do desafio: o Python calcula, a IA só explica.
"""
import pandas as pd


def _concluidos(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    out = df[df["status"] == "concluído"]
    if categoria and categoria != "Todas":
        out = out[out["categoria"] == categoria]
    return out


def receita_total(df, categoria=None) -> float:
    return round(float(_concluidos(df, categoria)["receita"].sum()), 2)


def total_pedidos(df, categoria=None) -> int:
    return int(len(_concluidos(df, categoria)))


def ticket_medio(df, categoria=None) -> float:
    c = _concluidos(df, categoria)
    return round(float(c["receita"].mean()), 2) if len(c) else 0.0


def clientes_unicos(df, categoria=None) -> int:
    return int(_concluidos(df, categoria)["cliente_id"].nunique())


def taxa_cancelamento(df, categoria=None) -> float:
    base = df if not categoria or categoria == "Todas" else df[df["categoria"] == categoria]
    if not len(base):
        return 0.0
    return round(float((base["status"] == "cancelado").mean() * 100), 2)


def receita_por_mes(df, categoria=None) -> list[dict]:
    c = _concluidos(df, categoria).copy()
    c["mes"] = c["data"].dt.to_period("M").dt.to_timestamp()
    g = c.groupby("mes")["receita"].sum().reset_index()
    return [{"mes": d.strftime("%Y-%m"), "receita": round(float(v), 2)}
            for d, v in zip(g["mes"], g["receita"])]


def receita_por_categoria(df) -> list[dict]:
    g = _concluidos(df).groupby("categoria")["receita"].sum().sort_values(ascending=False)
    return [{"categoria": k, "receita": round(float(v), 2)} for k, v in g.items()]


# --- Melhorias escolhidas -------------------------------------------------
def top_cidades(df, limite: int = 5) -> list[dict]:
    """Melhoria 1: gráfico/dado das cidades que mais vendem."""
    g = (_concluidos(df).groupby("cidade")["receita"].sum()
         .sort_values(ascending=False).head(int(limite)))
    return [{"cidade": k, "receita": round(float(v), 2)} for k, v in g.items()]


def receita_media_por_cliente(df, categoria=None) -> float:
    """Melhoria 2: métrica nova — receita média por cliente único."""
    clientes = clientes_unicos(df, categoria)
    return round(receita_total(df, categoria) / clientes, 2) if clientes else 0.0


def receita_periodo(df, data_inicio: str, data_fim: str) -> dict:
    """Melhoria 3: intenção nova com parâmetro de período de datas."""
    ini, fim = pd.to_datetime(data_inicio), pd.to_datetime(data_fim)
    c = _concluidos(df)
    sel = c[(c["data"] >= ini) & (c["data"] <= fim)]
    return {"data_inicio": str(ini.date()), "data_fim": str(fim.date()),
            "receita": round(float(sel["receita"].sum()), 2),
            "pedidos": int(len(sel))}
