from src.extract import extract

df = extract("data/raw/Online Retail.xlsx")
print("Rows extracted:", len(df))