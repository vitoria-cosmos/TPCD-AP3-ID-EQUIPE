from processamento.data_wrangler import DataWrangler
import pandas as pd
import math
from functools import reduce


def calculate_avg_editions_by_period(
        df: pd.DataFrame,
        subject: str,
        bin_size: int = 100
    ) -> pd.DataFrame:
        """
        Filtra registros válidos, discretiza first_publish_year em faixas temporais
        e calcula a média de edition_count por quantidade de livros usando Map-Reduce-Filter.
        """
        required_cols = {"first_publish_year", "edition_count"}
        if df.empty or not required_cols.issubset(df.columns):
            return pd.DataFrame()

        raw_records = df[["first_publish_year", "edition_count"]].to_dict(orient="records")

        # FILTER: Mantém apenas livros com ano de 1ª publicação e edições numéricos válidos
        filtered_records = list(filter(
            lambda r: (
                pd.notna(r.get("first_publish_year"))
                and pd.notna(r.get("edition_count"))
                and isinstance(r["first_publish_year"], (int, float))
                and isinstance(r["edition_count"], (int, float))
                and not math.isnan(r["first_publish_year"])
                and not math.isnan(r["edition_count"])
            ),
            raw_records
        ))

        # MAP: Discretiza o ano na faixa temporal e projeta para (periodo, (edition_count, 1))
        dw = DataWrangler()
        mapped_records = list(map(
            lambda r: (
                dw._categorize_year_bin(r["first_publish_year"], bin_size),
                (float(r["edition_count"]), 1)
            ),
            filtered_records
        ))

        # REDUCE: Soma edições e quantidade de livros por faixa temporal
        aggregated = reduce(
            lambda acc, item: {
                **acc,
                item[0]: (
                    acc.get(item[0], (0.0, 0))[0] + item[1][0],
                    acc.get(item[0], (0.0, 0))[1] + item[1][1]
                )
            },
            mapped_records,
            {}
        )

        if not aggregated:
            return pd.DataFrame()

        # Calcula a média final (total_editions / total_books) ordenada cronologicamente
        result_rows = [
            {
                "subject": subject,
                "period": period,
                "avg_editions": round(total_editions / total_books, 2),
                "book_count": total_books
            }
            for period, (total_editions, total_books) in sorted(aggregated.items())
        ]

        return pd.DataFrame(result_rows)


def aggregate_author_editions_by_subject(author_works_map: dict[str, list[dict]]) -> pd.DataFrame:
    """
    Recebe {nome_autor: lista_de_obras} e retorna um DataFrame com colunas:
    ['author', 'subject', 'macro_area', 'total_editions', 'book_count']
    """
    dw = DataWrangler()
    normalized_rows: list[dict] = []

    for author_name, works in author_works_map.items():
        seen_keys: set[str] = set()
        for work in works:
            work_key = str(work.get("key") or work.get("title") or "")
            if work_key in seen_keys:
                continue
            seen_keys.add(work_key)

            editions = work.get("edition_count", 0)
            if editions is None or (isinstance(editions, float) and math.isnan(editions)):
                editions = 0

            subject_label, macro_area = dw.classify_book_subject(work.get("subject"))
            normalized_rows.append({
                "author": author_name,
                "subject": subject_label,
                "macro_area": macro_area,
                "edition_count": int(editions),
            })

    # FILTER: mantém registros válidos
    valid_rows = list(filter(lambda r: r["edition_count"] >= 0, normalized_rows))
    if not valid_rows:
        return pd.DataFrame()

    # MAP: projeta para chave (author, subject, macro_area) -> (edition_count, 1)
    mapped = list(map(
        lambda r: ((r["author"], r["subject"], r["macro_area"]), (r["edition_count"], 1)),
        valid_rows,
    ))

    # REDUCE: soma edições e quantidade de obras por (autor, subject, macro_area)
    aggregated = reduce(
        lambda acc, item: {
            **acc,
            item[0]: (
                acc.get(item[0], (0, 0))[0] + item[1][0],
                acc.get(item[0], (0, 0))[1] + item[1][1],
            ),
        },
        mapped,
        {},
    )

    result = [
        {
            "author": author,
            "subject": subject,
            "macro_area": macro_area,
            "total_editions": total_ed,
            "book_count": books,
        }
        for (author, subject, macro_area), (total_ed, books) in aggregated.items()
    ]

    return pd.DataFrame(result)


def calculate_author_editions_and_languages(author_works_map: dict[str, list[dict]]) -> pd.DataFrame:
        dw = DataWrangler()
        normalized_works: list[dict] = []

        for author_name, works in author_works_map.items():
            # Faz cópia rasa de cada dict para não mutar o cache original de 'works'
            copied_works = [dict(w) for w in works]
            cleaned_works = dw.extract_names_from_lists(copied_works, ignore_keys=[])

            seen_keys: set[str] = set()
            for work in cleaned_works:
                work_key = str(work.get("key") or work.get("title") or "")
                if work_key in seen_keys:
                    continue
                seen_keys.add(work_key)

                raw_editions = work.get("edition_count", 0)
                if raw_editions is None or (isinstance(raw_editions, float) and math.isnan(raw_editions)):
                    editions = 0
                else:
                    try:
                        editions = int(raw_editions)
                    except (TypeError, ValueError):
                        editions = 0

                raw_lang = work.get("language")
                if isinstance(raw_lang, str):
                    langs = [code.strip() for code in raw_lang.split(",") if code.strip()]
                elif isinstance(raw_lang, (list, tuple, set)):
                    langs = [str(code).strip() for code in raw_lang if code is not None and str(code).strip()]
                else:
                    langs = []

                normalized_works.append({
                    "author": author_name,
                    "edition_count": editions,
                    "languages": langs,
                })

        valid_works = list(filter(lambda item: item["edition_count"] >= 0, normalized_works))
        if not valid_works:
            return pd.DataFrame()

        mapped = list(map(
            lambda item: (item["author"], (item["edition_count"], item["languages"], 1)),
            valid_works,
        ))

        aggregated = reduce(
            lambda acc, entry: {
                **acc,
                entry[0]: (
                    acc.get(entry[0], (0, [], 0))[0] + entry[1][0],
                    acc.get(entry[0], (0, [], 0))[1] + entry[1][1],
                    acc.get(entry[0], (0, [], 0))[2] + entry[1][2],
                ),
            },
            mapped,
            {},
        )

        rows = []
        for author_name, (total_editions, all_langs_of_author, books_count) in aggregated.items():
            lang_freq = dw.frequency_counting(all_langs_of_author)
            sorted_langs = sorted(lang_freq.keys())
            rows.append({
                "author": author_name,
                "total_editions": total_editions,
                "unique_languages_count": len(sorted_langs),
                "languages_list": ", ".join(sorted_langs) if sorted_langs else "Nenhum idioma informado",
                "books_count": books_count,
            })

        return pd.DataFrame(rows)