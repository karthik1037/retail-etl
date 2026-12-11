def transform(df):
    df = df.drop_duplicates().copy()
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)
    df["Description"] = df["Description"].str.strip()

    rules = [
        ("cancelled invoice", df["InvoiceNo"].str.startswith("C")),
        ("non-positive quantity", df["Quantity"] <= 0),
        ("non-positive price", df["UnitPrice"] <= 0),
        ("missing customer", df["CustomerID"].isna()),
        ("missing description", df["Description"].isna()),
    ]

    df["reject_reason"] = None
    for reason, mask in rules:
        df.loc[mask & df["reject_reason"].isna(), "reject_reason"] = reason

    rejected = df[df["reject_reason"].notna()]
    clean = df[df["reject_reason"].isna()].drop(columns="reject_reason").copy()

    clean["CustomerID"] = clean["CustomerID"].astype(int)
    clean["Revenue"] = clean["Quantity"] * clean["UnitPrice"]
    clean["InvoiceMonth"] = clean["InvoiceDate"].dt.to_period("M").astype(str)

    return clean, rejected

