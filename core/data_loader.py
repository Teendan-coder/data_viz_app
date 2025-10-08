import pandas as pd

def load_csv(path):
    df = pd.read_csv(path)
    return df

def load_excel(path, sheet_name=0):
    df = pd.read_excel(path, sheet_name=sheet_name)
    return df

def preview_df(df, n=5):
    return df.head(n)
