from __future__ import annotations
from collections import Counter
import re
import pandas as pd

def frequencies(frame: pd.DataFrame, column: str, top_n: int = 10) -> pd.DataFrame: #Contagem de cada categoria
    """Conta ocorrências de etiquetas nos registros (não pessoas distintas na base global)."""
    counter = Counter()
    if column not in frame:
        return pd.DataFrame(columns=["Categoria", "Quantidade"])
    for values in frame[column]:
        if isinstance(values, list):
            counter.update(set(x.strip() for x in values if isinstance(x, str) and x.strip()))
    return pd.DataFrame(counter.most_common(top_n), columns=["Categoria", "Quantidade"])

def by_decade(frame: pd.DataFrame) -> pd.DataFrame: #Contagem por década
    if "Ano" not in frame:
        return pd.DataFrame(columns=["Década", "Quantidade"])
    years = pd.to_numeric(frame["Ano"], errors="coerce").dropna()
    if years.empty:
        return pd.DataFrame(columns=["Década", "Quantidade"])
    decades = ((years.astype(int) // 10) * 10).value_counts().sort_index()
    return pd.DataFrame({"Década": decades.index.astype(int), "Quantidade": decades.values})

def book_metrics(frame: pd.DataFrame) -> dict: #calcular indicadores estatísticos
    if frame.empty:
        return {"total": 0, "with_year": 0, "mean_editions": None, "subjects": 0}
    ed = pd.to_numeric(frame["Edições"], errors="coerce")
    subjects = set()
    for values in frame["_assuntos"]:
        if isinstance(values, list):
            subjects.update(values)
    return {
        "total": len(frame),
        "with_year": int(frame["Ano"].notna().sum()),
        "mean_editions": float(ed.mean()) if ed.notna().any() else None,
        "subjects": len(subjects),
    }