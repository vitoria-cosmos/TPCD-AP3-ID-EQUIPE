import pandas as pd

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
        docs_treated = self.extract_names_from_lists(list_of_dictionarys)
        return pd.DataFrame(docs_treated, columns=docs_treated[0])


    def extract_names_from_lists(self, list_of_dicts:list):
        for registry in list_of_dicts:
            for key, value in registry.items():
                if isinstance(value, list):
                    if len(value) == 1:
                        registry[key] = str(value[0].strip())
        return list_of_dicts
    

    def language_frequencies(self, languages_data):
        if languages_data is None:
            return {}

        if isinstance(languages_data, pd.Series):
            if languages_data.empty:
                return {}
            items = languages_data.dropna().tolist()
        elif isinstance(languages_data, [list, tuple]):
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