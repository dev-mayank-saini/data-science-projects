import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://localhost/retail")
df = pd.read_csv("data/online_retail_II.csv", encoding="latin1")
df.columns = ["invoice","stock_code","description","quantity",
              "invoice_date","price","customer_id","country"]
df["invoice_date"] = pd.to_datetime(df["invoice_date"])
df["customer_id"] = df["customer_id"].astype("Int64").astype(str)
df["customer_id"] = df["customer_id"].replace("<NA>", None)
df["invoice"] = df["invoice"].astype(str)
df["stock_code"] = df["stock_code"].astype(str)
df.to_sql("raw_transactions", engine, if_exists="append",
          index=False, chunksize=50000)
print("Loaded rows:", len(df))
