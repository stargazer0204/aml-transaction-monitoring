import duckdb
from pathlib import Path

# --- Paths ---------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "HI-Small_Trans.csv"
DB_PATH = PROJECT_ROOT / "data" / "aml.duckdb"

# --- Connect (creates the database file if it doesn't exist) -------------
con = duckdb.connect(str(DB_PATH))

# --- Load the CSV into a table with clean column names --------------------
con.execute(f"""
    CREATE OR REPLACE TABLE transactions AS
    SELECT *
    FROM read_csv(
        '{CSV_PATH.as_posix()}',
        header = true,
        timestampformat = '%Y/%m/%d %H:%M',
        columns = {{
            'ts': 'TIMESTAMP',
            'from_bank': 'VARCHAR',
            'from_account': 'VARCHAR',
            'to_bank': 'VARCHAR',
            'to_account': 'VARCHAR',
            'amount_received': 'DOUBLE',
            'receiving_currency': 'VARCHAR',
            'amount_paid': 'DOUBLE',
            'payment_currency': 'VARCHAR',
            'payment_format': 'VARCHAR',
            'is_laundering': 'INTEGER'
        }}
    )
""")

# --- Sanity checks -----------------------------------------------------------
total = con.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
print(f"Rows loaded: {total:,}")

print("\nLaundering vs normal:")
print(con.execute("""
    SELECT is_laundering,
           COUNT(*) AS n,
           ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 3) AS pct
    FROM transactions
    GROUP BY is_laundering
    ORDER BY is_laundering
""").df())

print("\nDate range:")
print(con.execute("SELECT MIN(ts) AS first_txn, MAX(ts) AS last_txn FROM transactions").df())

print("\nPayment formats:")
print(con.execute("""
    SELECT payment_format, COUNT(*) AS n
    FROM transactions
    GROUP BY payment_format
    ORDER BY n DESC
""").df())

con.close()
print(f"\nDatabase saved at: {DB_PATH}")