import pandas as pd

class DataWrangler():
    def __init__(self):
        pass

    def convert_to_dataframe(self, dictionary:dict):
        return pd.DataFrame(dictionary, columns=dictionary[0])
