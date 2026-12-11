
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent

INPUT_FILE = ROOT / "Online Retail.csv"
OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "featured_data.csv"

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Original dataset not found: {INPUT_FILE}"
    )

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading Online Retail.csv...")

try:
    df = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")
except UnicodeDecodeError:
    df = pd.read_csv(INPUT_FILE, encoding="latin1")

print("Original shape:", df.shape)

required = [
    "InvoiceNo", "StockCode", "Quantity",
    "InvoiceDate", "UnitPrice", "CustomerID", "Country"
]

missing = [col for col in required if col not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

df = df.dropna(
    subset=["InvoiceNo", "StockCode", "Quantity",
            "InvoiceDate", "UnitPrice"]
)

df = df[
    ~df["InvoiceNo"].astype(str).str.startswith("C")
].copy()

df = df[
    (df["Quantity"] > 0) &
    (df["UnitPrice"] > 0)
].copy()

df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

df.to_csv(OUTPUT_FILE, index=False)

print("\nSUCCESS!")
print("Saved:", OUTPUT_FILE)
print("Final rows:", len(df))
print("Customers:", df["CustomerID"].nunique())
print("Orders:", df["InvoiceNo"].nunique())
print("Products:", df["StockCode"].nunique())
print("Revenue:", round(df["TotalPrice"].sum(), 2))
