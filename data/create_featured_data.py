
from pathlib import Path
import pandas as pd

# Project directory
PROJECT_ROOT = Path(__file__).resolve().parent

# Original dataset
INPUT_FILE = PROJECT_ROOT / "Online Retail.csv"

# Output directory
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "featured_data.csv"

print("Loading original retail dataset...")

# Read CSV with encoding fallback
try:
    df = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")
except UnicodeDecodeError:
    df = pd.read_csv(INPUT_FILE, encoding="latin1")

print("Original dataset shape:", df.shape)
print("Columns:", df.columns.tolist())

# Check required columns
required_columns = [
    "InvoiceNo",
    "StockCode",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country"
]

missing = [col for col in required_columns if col not in df.columns]

if missing:
    raise ValueError(f"Missing required columns: {missing}")

# Convert numeric columns
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")

# Convert invoice dates
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

# Remove invalid records
df = df.dropna(
    subset=["InvoiceNo", "StockCode", "Quantity",
            "UnitPrice", "InvoiceDate"]
)

# Remove cancelled invoices
df = df[
    ~df["InvoiceNo"].astype(str).str.startswith("C")
]

# Remove invalid quantities and prices
df = df[
    (df["Quantity"] > 0) &
    (df["UnitPrice"] > 0)
].copy()

# Create total revenue column
df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

# Save processed dataset
df.to_csv(OUTPUT_FILE, index=False)

print("\nFEATURED DATA GENERATED SUCCESSFULLY!")
print("Output:", OUTPUT_FILE)
print("Final dataset shape:", df.shape)
print("Unique customers:", df["CustomerID"].nunique())
print("Unique products:", df["StockCode"].nunique())
print("Unique orders:", df["InvoiceNo"].nunique())
print("Total revenue:", round(df["TotalPrice"].sum(), 2))
print("\nFirst five records:")
print(df.head())
