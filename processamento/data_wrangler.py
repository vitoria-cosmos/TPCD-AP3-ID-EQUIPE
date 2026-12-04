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


    def extract_names_from_lists(self, list_of_names:list):
        for registry in list_of_names:
            for key, value in registry.items():
                if isinstance(value, list):
                    if len(value) == 1:
                        registry[key] = value[0]
        return list_of_names
            
