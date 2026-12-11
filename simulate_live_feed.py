"""
NeuralRetail - Live Transaction Simulator

Simulates incoming retail transactions using demo data.
Assigns the current date and time to every transaction.

Run: python simulate_live_feed.py
Stop: Ctrl + C
"""

import csv
import time
from pathlib import Path
from datetime import datetime

# =====================================================
# FILE PATHS
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parent

SOURCE = PROJECT_DIR / "NeuralRetail_realtime_demo_data.csv"
OUTPUT = PROJECT_DIR / "live_transactions.csv"

DELAY_SECONDS = 2

# =====================================================
# CHECK SOURCE FILE
# =====================================================

if not SOURCE.exists():
    print(f"ERROR: Source file not found: {SOURCE}")
    raise SystemExit(1)

try:
    with SOURCE.open("r", newline="", encoding="utf-8-sig") as src:
        reader = csv.DictReader(src)

        if not reader.fieldnames:
            print("ERROR: Source CSV is empty or has no headers.")
            raise SystemExit(1)

        fieldnames = reader.fieldnames
        transactions = list(reader)

except PermissionError:
    print("ERROR: Cannot access the source CSV.")
    print("Close the file in Excel and try again.")
    raise SystemExit(1)

if not transactions:
    print("ERROR: No transactions found in source CSV.")
    raise SystemExit(1)

# =====================================================
# START LIVE SIMULATION
# =====================================================

print("\n========================================")
print("  NeuralRetail Live Transaction Feed")
print("========================================")
print(f"Source: {SOURCE.name}")
print(f"Output: {OUTPUT.name}")
print(f"Total demo records: {len(transactions)}")
print(f"New transaction every {DELAY_SECONDS} seconds")
print("Press Ctrl+C to stop.\n")

try:
    with OUTPUT.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as dst:

        writer = csv.DictWriter(
            dst,
            fieldnames=fieldnames
        )

        writer.writeheader()
        dst.flush()

        transaction_number = 0

        # Continuously replay the demo transactions
        while True:

            for original_row in transactions:

                row = original_row.copy()

                # Assign current local date and time
                current_time = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                row["InvoiceDate"] = current_time

                writer.writerow(row)
                dst.flush()

                transaction_number += 1

                print(
                    f"[{current_time}] "
                    f"Transaction #{transaction_number} | "
                    f"Invoice: {row.get('InvoiceNo', 'N/A')} | "
                    f"Product: {row.get('StockCode', 'N/A')} | "
                    f"Quantity: {row.get('Quantity', 'N/A')} | "
                    f"Customer: {row.get('CustomerID', 'N/A')}"
                )

                time.sleep(DELAY_SECONDS)

except PermissionError:
    print("\nPERMISSION ERROR!")
    print("Windows cannot write to live_transactions.csv.")
    print("1. Close the CSV file in Excel.")
    print("2. Stop any other running simulator.")
    print("3. Check OneDrive synchronization.")
    print("4. Run the simulator again.")

except KeyboardInterrupt:
    print("\nLive transaction simulator stopped.")

print("\nSimulator finished.")
