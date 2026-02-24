import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(ROOT, ".env"))

ROOT = os.path.dirname(os.path.dirname(__file__))
CUSTOMERS_CSV = os.path.join(ROOT, "data", "customers.csv")
TX_CSV = os.path.join(ROOT, "data", "transactions.csv")
SCHEMA_SQL = os.path.join(ROOT, "etl_pipeline", "warehouse_schema.sql")

def pg_conn():
    return psycopg2.connect(
        host=os.getenv("PG_HOST"),
        port=int(os.getenv("PG_PORT")),
        dbname=os.getenv("PG_DB"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASS"),
    )

def run_schema(cur):
    with open(SCHEMA_SQL, "r", encoding="utf-8") as f:
        cur.execute(f.read())

def copy_from_df(cur, df, table_name, cols):
    # Use COPY FROM STDIN for speed
    import io
    buffer = io.StringIO()
    df.to_csv(buffer, index=False, header=False)
    buffer.seek(0)
    cur.copy_expert(
        f"COPY {table_name} ({', '.join(cols)}) FROM STDIN WITH (FORMAT CSV)",
        buffer
    )

def main():
    customers = pd.read_csv(CUSTOMERS_CSV)
    tx = pd.read_csv(TX_CSV)
    # Ensure timestamp parsed
    tx["tx_ts"] = pd.to_datetime(tx["tx_ts"], utc=True).dt.tz_convert(None)

    conn = pg_conn()
    conn.autocommit = False
    try:
        with conn.cursor() as cur:
            print("🧱 Creating schema...")
            run_schema(cur)

            print("⬆️ Loading customers...")
            copy_from_df(cur, customers, "customers", ["customer_id", "full_name", "country", "risk_level"])

            print("⬆️ Loading transactions...")
            copy_from_df(cur, tx, "transactions", ["tx_id", "sender_id", "receiver_id", "amount", "tx_ts"])

        conn.commit()
        print("✅ Postgres ETL load complete.")
    except Exception as e:
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()