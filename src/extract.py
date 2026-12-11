from pathlib import Path
import pandas as pd


def extract(path):
    file = Path(path)
    if not file.exists():
        raise FileNotFoundError(f"Input file not found: {file}")
    return pd.read_excel(file)