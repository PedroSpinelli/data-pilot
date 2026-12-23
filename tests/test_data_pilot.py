import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import llm
import metrics
from preprocess import carregar, limpar


@pytest.fixture(scope="module")
def df():
    return carregar()


def test_limpeza_padroniza_e_deduplica():
    bruto = pd.DataFrame({
        "pedido_id": [1, 1, 2], "data": ["2025-01-05", "2025-01-05", "2025-02-01"],
        "cliente_id": [1, 1, 2], "cidade": [" São Paulo ", " São Paulo ", "Recife"],
        "categoria": ["Beleza", "Beleza", "Esporte"], "produto": ["A", "A", "B"],
        "quantidade": [2, 2, 1], "preco_unitario": [10.0, 10.0, 50.0],
        "status": [" CONCLUÍDO ", " CONCLUÍDO ", "Cancelado"],
    })
    limpo = limpar(bruto)
    assert len(limpo) == 2
    assert set(limpo["status"]) == {"concluído", "cancelado"}
    assert limpo.loc[limpo["pedido_id"] == 1, "receita"].iloc[0] == 20.0


def test_metricas_batem_entre_si(df):
    receita = metrics.receita_total(df)
    pedidos = metrics.total_pedidos(df)
    assert receita > 0 and pedidos > 0
    assert metrics.ticket_medio(df) == pytest.approx(receita / pedidos, abs=0.02)
    soma_meses = sum(r["receita"] for r in metrics.receita_por_mes(df))
    assert soma_meses == pytest.approx(receita, abs=0.05)
    soma_cat = sum(r["receita"] for r in metrics.receita_por_categoria(df))
    assert soma_cat == pytest.approx(receita, abs=0.05)


def test_filtro_categoria(df):
    cat = sorted(df["categoria"].unique())[0]
    assert 0 < metrics.receita_total(df, cat) < metrics.receita_total(df)


def test_melhorias(df):
    cidades = metrics.top_cidades(df, 5)
    assert len(cidades) == 5
    assert cidades[0]["receita"] >= cidades[-1]["receita"]
    assert metrics.receita_media_por_cliente(df) == pytest.approx(
        metrics.receita_total(df) / metrics.clientes_unicos(df), abs=0.02)
    periodo = metrics.receita_periodo(df, "2025-06-01", "2025-06-30")
    assert periodo["receita"] > 0 and periodo["pedidos"] > 0


def test_ferramentas_e_chat_local(df, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    nomes = {t["function"]["name"] for t in llm.TOOLS}
    assert nomes == set(llm.FUNCOES)
    ferramenta, resposta = llm.perguntar(df, "Quais as cidades que mais vendem?")
    assert ferramenta == "top_cidades"
    assert metrics.top_cidades(df, 5)[0]["cidade"] in resposta
    ferramenta, resposta = llm.perguntar(df, "Qual a receita total?")
    assert ferramenta == "receita_total"
    assert "R$" in resposta
    with pytest.raises(ValueError):
        llm.executar_ferramenta(df, "nao_existe", {})
