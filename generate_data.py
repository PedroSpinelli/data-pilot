"""Gera sales.csv sintético e realista (origem documentada no README).

A base do Expert é indicada nas aulas em vídeo; como o link não estava
acessível neste ambiente, geramos uma base sintética determinística com a
mesma estrutura esperada pelo desafio, incluindo sujeiras propositais
(status com caixa/espaços variados e linhas duplicadas) para a etapa de
limpeza com pandas fazer sentido.
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 1200
categorias = {
    "Eletrônicos": (["Fone Bluetooth", "Mouse sem fio", "Teclado mecânico", "Monitor 24pol"], 120, 900),
    "Casa e Cozinha": (["Air fryer", "Jogo de panelas", "Luminária LED", "Cafeteira"], 60, 650),
    "Beleza": (["Kit skincare", "Secador de cabelo", "Perfume 100ml", "Escova elétrica"], 35, 420),
    "Esporte": (["Tênis de corrida", "Halter 10kg", "Tapete de yoga", "Garrafa térmica"], 40, 550),
    "Papelaria": (["Caderno pautado", "Kit canetas", "Mochila escolar", "Organizador de mesa"], 15, 280),
}
cidades = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Salvador",
           "Fortaleza", "Porto Alegre", "Recife", "Goiânia", "Manaus"]
pesos_cidade = [0.28, 0.18, 0.11, 0.09, 0.08, 0.07, 0.07, 0.05, 0.04, 0.03]
status_base = rng.choice(["concluído", "cancelado", "pendente"], size=N, p=[0.82, 0.10, 0.08])
# Sujeira proposital: caixa e espaços variados no status
status = []
for s in status_base:
    r = rng.random()
    status.append(s.upper() if r < 0.15 else (f" {s} " if r < 0.30 else s.capitalize()))

cats = rng.choice(list(categorias), size=N, p=[0.30, 0.25, 0.18, 0.15, 0.12])
produtos, precos = [], []
for c in cats:
    nomes, lo, hi = categorias[c]
    produtos.append(rng.choice(nomes))
    precos.append(round(float(rng.uniform(lo, hi)), 2))

df = pd.DataFrame({
    "pedido_id": range(1001, 1001 + N),
    "data": pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, N), unit="D"),
    "cliente_id": rng.integers(1, 401, N),
    "cidade": rng.choice(cidades, size=N, p=pesos_cidade),
    "categoria": cats,
    "produto": produtos,
    "quantidade": rng.integers(1, 5, N),
    "preco_unitario": precos,
    "status": status,
}).sort_values("data").reset_index(drop=True)
df["data"] = df["data"].dt.strftime("%Y-%m-%d")
# Duplicados propositais para a limpeza remover
df = pd.concat([df, df.sample(25, random_state=7)], ignore_index=True)
out = Path(__file__).parent / "data" / "sales.csv"
out.parent.mkdir(exist_ok=True)
df.to_csv(out, index=False)
print(f"{out}: {len(df)} linhas (com 25 duplicadas propositais)")
