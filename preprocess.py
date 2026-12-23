"""Limpeza do sales.csv com pandas (etapa 1 do desafio).

- converte datas
- padroniza status (minúsculas, sem espaços)
- remove duplicados
- cria coluna de receita (quantidade * preco_unitario)
- salva o arquivo limpo com ';' como separador e vírgula como decimal
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).parent
RAW = BASE / "data" / "sales.csv"
CLEAN = BASE / "data" / "sales_clean.csv"


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    df["categoria"] = df["categoria"].astype(str).str.strip()
    df["cidade"] = df["cidade"].astype(str).str.strip()
    df = df.dropna(subset=["data"]).drop_duplicates()
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    return df.sort_values("data").reset_index(drop=True)


def main() -> None:
    limpo = limpar(pd.read_csv(RAW))
    limpo.to_csv(CLEAN, index=False, sep=";", decimal=",")
    print(f"{CLEAN}: {len(limpo)} linhas limpas")


def carregar() -> pd.DataFrame:
    """Lê o arquivo limpo do mesmo jeito que foi salvo (';' e vírgula decimal)."""
    if not CLEAN.exists():
        main()
    df = pd.read_csv(CLEAN, sep=";", decimal=",", parse_dates=["data"])
    return df


if __name__ == "__main__":
    main()
