from src.extract import extract
from src.transform import transform

raw = extract("data/raw/Online Retail.xlsx")
clean, rejected = transform(raw)

print("Raw rows:", len(raw))
print("Clean rows:", len(clean))
print("Rejected rows:", len(rejected))
print(rejected["reject_reason"].value_counts())

