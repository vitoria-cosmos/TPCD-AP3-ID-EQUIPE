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
