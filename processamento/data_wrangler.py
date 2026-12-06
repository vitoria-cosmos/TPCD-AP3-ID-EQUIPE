import pandas as pd
from functools import reduce


SUBJECT_MAPPING_TABLE: list[dict[str, object]] = [
    # Ficção (diferentes subgêneros => mesma cor de macroárea)
    {"subject_label": "Ficção Científica", "macro_area": "Ficção", "keywords": ["science fiction", "sci-fi", "cyberpunk", "dystopia", "space opera", "time travel"]},
    {"subject_label": "Fantasia", "macro_area": "Ficção", "keywords": ["fantasy", "magic", "wizards", "dragons", "mythology", "fairy tales"]},
    {"subject_label": "Suspense e Mistério", "macro_area": "Ficção", "keywords": ["mystery", "detective", "thriller", "crime", "suspense", "noir", "espionage"]},
    {"subject_label": "Terror e Gótico", "macro_area": "Ficção", "keywords": ["horror", "ghost", "vampires", "gothic", "supernatural"]},
    {"subject_label": "Ficção Histórica e Aventura", "macro_area": "Ficção", "keywords": ["historical fiction", "adventure", "war stories", "western"]},
    {"subject_label": "Ficção Geral / Contos", "macro_area": "Ficção", "keywords": ["fiction", "short stories", "novels", "novella", "juvenile fiction", "young adult"]},

    # Literatura Clássica, Romance, Drama e Poesia
    {"subject_label": "Literatura Clássica", "macro_area": "Literatura & Artes", "keywords": ["classics", "classical literature", "world literature", "ancient literature"]},
    {"subject_label": "Romance", "macro_area": "Literatura & Artes", "keywords": ["romance", "love stories", "romantic"]},
    {"subject_label": "Drama e Teatro", "macro_area": "Literatura & Artes", "keywords": ["drama", "plays", "theater", "theatre", "tragedy", "comedy"]},
    {"subject_label": "Poesia", "macro_area": "Literatura & Artes", "keywords": ["poetry", "poems", "poets", "sonnets"]},

    # Ciências Sociais e Humanas
    {"subject_label": "História", "macro_area": "Ciências Sociais & Humanas", "keywords": ["history", "civilization", "world war", "ancient", "medieval", "historiography"]},
    {"subject_label": "Sociologia e Antropologia", "macro_area": "Ciências Sociais & Humanas", "keywords": ["sociology", "anthropology", "social conditions", "culture", "society", "social sciences"]},
    {"subject_label": "Filosofia e Religião", "macro_area": "Ciências Sociais & Humanas", "keywords": ["philosophy", "ethics", "logic", "metaphysics", "religion", "theology", "spirituality"]},
    {"subject_label": "Política, Direito e Economia", "macro_area": "Ciências Sociais & Humanas", "keywords": ["politics", "political science", "government", "law", "economics", "economy", "finance"]},
    {"subject_label": "Psicologia e Educação", "macro_area": "Ciências Sociais & Humanas", "keywords": ["psychology", "psychoanalysis", "education", "pedagogy", "teaching"]},

    # Biografias e Memórias
    {"subject_label": "Biografias e Memórias", "macro_area": "Biografias & Relatos", "keywords": ["biography", "biographies", "autobiography", "memoirs", "diaries", "correspondence", "letters"]},

    # Ciências Exatas e Tecnologia
    {"subject_label": "Matemática e Estatística", "macro_area": "Exatas & Tecnologia", "keywords": ["mathematics", "math", "algebra", "calculus", "geometry", "statistics", "probability"]},
    {"subject_label": "Física, Química e Astronomia", "macro_area": "Exatas & Tecnologia", "keywords": ["physics", "chemistry", "astronomy", "astrophysics", "cosmology", "mechanics"]},
    {"subject_label": "Tecnologia e Computação", "macro_area": "Exatas & Tecnologia", "keywords": ["computer", "computing", "programming", "software", "technology", "engineering", "artificial intelligence", "data"]},

    # Ciências Biológicas e Saúde
    {"subject_label": "Ciências Biológicas e Saúde", "macro_area": "Biológicas & Saúde", "keywords": ["biology", "botany", "zoology", "ecology", "evolution", "genetics", "medicine", "health", "anatomy"]},
]

MACRO_AREA_COLORS: dict[str, str] = {
    "Ficção": "#2E6F95",                     # Azul petróleo
    "Literatura & Artes": "#9B5DE5",         # Roxo
    "Ciências Sociais & Humanas": "#E07A5F", # Terracota
    "Biografias & Relatos": "#F2CC8F",       # Âmbar suave
    "Exatas & Tecnologia": "#2A9D8F",        # Verde-água
    "Biológicas & Saúde": "#52B788",         # Verde folha
    "Não Identificado": "#ADB5BD",           # Cinza neutro
}


class DataWrangler():
    def __init__(self):
        pass

    def convert_to_dataframe(self, list_of_dictionarys:list[dict]):
        '''for registry in list_of_dictionarys:
            for key, value in registry.items():
                if isinstance(value, list):
                    if len(value) == 1:
                        registry[key] = value[0]
        return pd.DataFrame(list_of_dictionarys, columns=list_of_dictionarys[0])'''
        if not list_of_dictionarys:
            return pd.DataFrame()
        docs_treated = self.extract_names_from_lists(list_of_dictionarys)
        return pd.DataFrame(docs_treated, columns=docs_treated[0])


    def sort_values(self, values):
        """
        Conta e ordena decrescentemente os valores de uma Series do pandas.

        Args:
            series (pd.Series): Series contendo strings simple, listas de strings, ou valores nulos (NaN).

        Returns:
            dict[str, int]: Dicionário ordenado de forma decrescente pelos valores.
        """
        all_strings = reduce(
            lambda acc, item: acc + (
                list(item) if isinstance(item, list)
                else [item] if isinstance(item, str)
                else []
            ),
            values.dropna(),
            []
        )

        freq = self.frequency_counting(all_strings)

        return dict(
            sorted(
                freq.items(),
                key=lambda item: item[1],
                reverse=True
            )
        )

    def frequency_counting(self, list_of_strings:list):
        freq = reduce(
            lambda acc, language: {**acc, language.strip(): acc.get(language.strip(), 0) + 1}
            if language.strip() else acc,
            list_of_strings,
            {}
        )
        return freq


    def extract_names_from_lists(self, list_of_dicts: list, ignore_keys: list[str] = ["language"]):
        for registry in list_of_dicts:
            for key, value in registry.items():
                if key in ignore_keys:
                    continue
                if isinstance(value, list):
                    if len(value) == 1:
                        registry[key] = str(value[0]).strip()
                    elif len(value) > 1:
                        registry[key] = ", ".join(str(v).strip() for v in value)
                    else:
                        registry[key] = None
        return list_of_dicts

    '''
    def language_frequencies(self, languages_data):
        if languages_data is None:
            return {}

        if isinstance(languages_data, pd.Series):
            if languages_data.empty:
                return {}
            items = languages_data.dropna().tolist()
        elif isinstance(languages_data, (list, tuple)):
            if len(languages_data) == 0:
                return {}
            items = list(languages_data)
        else:
            return {}

        frequencies: dict[str, int] = {}

        for item in items:
            if item is None:
                continue

            if isinstance(item, (list, tuple, set)):
                candidates = list(item)
            elif isinstance(item, str):
                candidates = [item]
            else:
                candidates = [str(item)]

            for lang in candidates:
                if lang is None:
                    continue
                cleaned = str(lang).strip()
                if cleaned:
                    frequencies[cleaned] = frequencies.get(cleaned, 0) + 1

        return frequencies
    '''

    def _filter_unused_rows(
        self,
        df: pd.DataFrame,
        group_col: str,
        target_item: str,
        unique_col: str,
        used_items: set,
        limit: int
    ) -> pd.DataFrame:
        filtro = df.apply(
            lambda row: (
                (target_item in row[group_col] if isinstance(row[group_col], (list, tuple, set)) else row[group_col] == target_item)
                and (row[unique_col] not in used_items)
            ),
            axis=1
        )
        return df[filtro].head(limit)


    def _extract_column_values(self,df_cleaned: pd.DataFrame, col_name: str, null_fallback: str | None = None) -> list:
        if col_name not in df_cleaned.columns:
            return []
        if null_fallback is not None:
            return df_cleaned[col_name].fillna(null_fallback).tolist()
        return df_cleaned[col_name].dropna().tolist()


    def build_grouped_summary_df(
        self,
        df: pd.DataFrame,
        sorted_counts: dict[str, int],
        group_col: str,
        detail_cols: list[str],
        unique_col: str,
        null_fallbacks: dict[str, str] | None = None,
        limit: int = 5
    ) -> pd.DataFrame:
        """
        Constrói um DataFrame resumido a partir de uma contagem ordenada.
        
        Args:
            df: DataFrame original.
            sorted_counts: Dicionário ordenado {item: contagem} vindo de sort_values().
            group_col: Coluna principal usada no agrupamento (ex: 'language').
            detail_cols: Lista das colunas extras que você quer extrair (ex: ['author_name', 'title']).
            unique_col: Coluna usada para não repetir registros entre grupos (ex: 'title').
            null_fallbacks: Dicionário opcional com texto padrão para nulos (ex: {'author_name': 'Autor desconhecido'}).
            limit: Máximo de exemplos por grupo.
        """
        rows = []
        used_items = set()
        null_fallbacks = null_fallbacks or {}

        for item, count in sorted_counts.items():
            sub_df = self._filter_unused_rows(df, group_col, item, unique_col, used_items, limit)

            if sub_df.empty:
                continue

            # Ignora a coluna principal na limpeza para manter listas intactas
            clean_records = self.extract_names_from_lists(
                sub_df.to_dict(orient="records"), 
                ignore_keys=[group_col]
            )
            sub_df_cleaned = pd.DataFrame(clean_records)

            # Monta a linha dinamicamente para qualquer quantidade de colunas em detail_cols
            row_data = {group_col: item, "count": count}
            for col in detail_cols:
                row_data[col] = self._extract_column_values(sub_df_cleaned, col, null_fallbacks.get(col))

            # Atualiza o conjunto de itens únicos usados
            if unique_col in row_data:
                used_items.update(row_data[unique_col])

            rows.append(row_data)

        return pd.DataFrame(rows)


    def _categorize_year_bin(self, year:int, bin_size:int = 100) -> str:
        year_int = int(year)
        start_year = (year_int // bin_size) * bin_size
        end_year = start_year + bin_size - 1
        return f"{start_year}-{end_year}"


    def _flatten_subject_records(self, df:pd.DataFrame, bin_size:int) -> list[dict]:
        records = []
        for _, row in df.iterrows():
            subjects = row.get("subject")
            year = row.get("first_publish_year")
            editions = row.get("edition_count")

            if isinstance(subjects, (list, tuple, set)):
                subject_list = [str(s).strip() for s in subjects if s]
            elif isinstance(subjects, str) and subjects.strip():
                subject_list = [subjects.strip()]
            else:
                subject_list = []

            for subj in subject_list:
                records.append({
                    "subject": subj,
                    "period": self._categorize_year_bin(year, bin_size) if pd.notna(year) else None,
                    "edition_count": editions
                })
        return records



    # Discretização Dinâmica do Ano de 1ª Publicação
    def _categorize_year_bin(self, year: int | float, bin_size: int) -> str:
        year_int = int(year)
        start_year = (year_int // bin_size) * bin_size
        end_year = start_year + bin_size - 1
        return f"{start_year}-{end_year}"

    
    # Pivotagem para Colunas Dinâmicas por Intervalo
    def build_period_columns_df(self, long_avg_df: pd.DataFrame) -> pd.DataFrame:
        """
        Transforma as faixas temporais em colunas dinâmicas conforme o range de anos encontrado.
        """
        if long_avg_df.empty:
            return pd.DataFrame()

        pivot_df = long_avg_df.pivot(index="subject", columns="period", values="avg_editions")
        pivot_df = pivot_df.reindex(sorted(pivot_df.columns), axis=1).reset_index()
        pivot_df.columns.name = None
        return pivot_df
    

    def classify_book_subject(self, raw_subjects: object) -> tuple[str, str]:
        """
        Recebe o campo 'subject' de uma obra e retorna (subject_classificado, macro_area).
        Retorna ('Não identificado', 'Não Identificado') quando ausente ou sem correspondência.
        """
        if isinstance(raw_subjects, (list, tuple, set)):
            tags = [str(s).strip().lower() for s in raw_subjects if s and str(s).strip()]
        elif isinstance(raw_subjects, str) and raw_subjects.strip():
            tags = [raw_subjects.strip().lower()]
        else:
            return "Não identificado", "Não Identificado"

        if not tags:
            return "Não identificado", "Não Identificado"

        joined_tags = " | ".join(tags)
        for rule in SUBJECT_MAPPING_TABLE:
            for kw in rule["keywords"]:
                if kw in joined_tags:
                    return str(rule["subject_label"]), str(rule["macro_area"])

        return "Não identificado", "Não Identificado"