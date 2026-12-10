#extract.py
import pandas as pd


def extract(file_path):
    df = pd.read_csv(file_path)

    print(f"Extracted shape: {df.shape}")
    return df