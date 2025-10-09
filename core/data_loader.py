import pandas as pd

def load_csv(path):
    return pd.read_csv(path)

def load_excel(path, sheet_name=0):
    return pd.read_excel(path, sheet_name=sheet_name)
