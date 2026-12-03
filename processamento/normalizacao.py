from __future__ import annotations
from collections.abc import Iterable
import re
import pandas as pd

COLUNAS = ["Título", "Autores", "Ano", "Edições", "Assuntos", "Link", "_autores", "_assuntos"]

def _string_list(value) -> list[str]: #Receber um valor e devolver uma lista contendo apenas strings validas
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if isinstance(item, str) and item.strip()]

def _safe_int(value): #Transformar valores em números inteiros não negativos, para não interromper o programa em caso de falha
    if value is None or isinstance(value, bool):
        return None
    try:
        number = int(value)
        return number if number >= 0 else None
    except (TypeError, ValueError, OverflowError):
        return None

def _work_url(key: str) -> str: #Transformar o identificador da obra em um endereço no catálago da Open Library
    if not isinstance(key, str):
        return ""
    # Aceita apenas IDs de obra conhecidos; evita gerar links arbitrários.
    match = re.search(r"OL\d+W$", key)
    return f"https://openlibrary.org/works/{match.group(0)}" if match else ""


def normalize_books(docs: Iterable[dict]) -> pd.DataFrame: #Transformar os registros em um dataframe sobre os livros
    rows = []
    for item in docs:
        if not isinstance(item, dict):
            continue
        authors = _string_list(item.get("author_name"))
        subjects = _string_list(item.get("subject"))
        rows.append({
            "Título": str(item.get("title") or "Título indisponível"),
            "Autores": ", ".join(authors) if authors else "Não informado",
            "Ano": _safe_int(item.get("first_publish_year")),
            "Edições": _safe_int(item.get("edition_count")),
            "Assuntos": ", ".join(subjects[:3]) if subjects else "Não informado",
            "Link": _work_url(item.get("key", "")),
            "_autores": authors,
            "_assuntos": subjects,
        })
    return pd.DataFrame(rows, columns=COLUNAS)

def normalize_subject_works(works: Iterable[dict]) -> pd.DataFrame: #adaptar os dados da Subjects API ao mesmo formato produzido na função anterior da Search API
    books = []
    for work in works:
        if not isinstance(work, dict):
            continue
        authors = []
        for author in work.get("authors", []):
            if isinstance(author, dict):
                name = author.get("name")
                if isinstance(name, str) and name.strip():
                    authors.append(name.strip())
        books.append({
            "title": work.get("title"),
            "author_name": authors,
            "first_publish_year": work.get("first_publish_year"),
            "edition_count": work.get("edition_count"),
            "subject": work.get("subject", []),
            "key": work.get("key", ""),
        })
    return normalize_books(books)

def normalize_author_works(entries: Iterable[dict], name_author:str) -> pd.DataFrame: #Obras de Authors API em uma tabela
    rows = []
    for work in entries:
        if not isinstance(work, dict):
            continue
        subjects = _string_list(work.get("subjects"))
        date = str(work.get("first_publish_date") or "Não informado")
        rows.append({
            "Nome": name_author, 
            "Título": str(work.get("title") or "Título indisponível"),
            "Primeira publicação (texto)": date,
            "Assuntos": ", ".join(subjects[:4]) if subjects else "Não informado",
            "Link": _work_url(work.get("key", "")),
            "_assuntos": subjects,
        })
    return pd.DataFrame(rows, columns=["Nome", "Título", "Primeira publicação (texto)", "Assuntos", "Link", "_assuntos"])

