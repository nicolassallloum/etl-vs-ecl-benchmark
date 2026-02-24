import os
import time
import pandas as pd
import psycopg2
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(ROOT, ".env"))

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
    import io
    buffer = io.StringIO()
    df.to_csv(buffer, index=False, header=False)
    buffer.seek(0)
    cur.copy_expert(
        f"COPY {table_name} ({', '.join(cols)}) FROM STDIN WITH (FORMAT CSV)",
        buffer
    )


def main():
    total_start = time.perf_counter()

    print("📂 Reading CSV files...")
    customers = pd.read_csv(CUSTOMERS_CSV)
    tx = pd.read_csv(TX_CSV)
    tx["tx_ts"] = pd.to_datetime(tx["tx_ts"], utc=True).dt.tz_convert(None)

    conn = pg_conn()
    conn.autocommit = False

    try:
        with conn.cursor() as cur:

            print("🧱 Creating schema...")
            run_schema(cur)

            print("⬆️ Loading customers...")
            start_customers = time.perf_counter()
            copy_from_df(cur, customers, "customers",
                         ["customer_id", "full_name", "country", "risk_level"])
            customers_time = time.perf_counter() - start_customers

            print("⬆️ Loading transactions...")
            start_tx = time.perf_counter()
            copy_from_df(cur, tx, "transactions",
                         ["tx_id", "sender_id", "receiver_id", "amount", "tx_ts"])
            tx_time = time.perf_counter() - start_tx

        conn.commit()

        total_time = time.perf_counter() - total_start

        print("\n✅ Postgres ETL load complete.")
        print("====================================")
        print(f"Customers load time     : {customers_time:.4f} sec")
        print(f"Transactions load time  : {tx_time:.4f} sec")
        print(f"Total ETL process time  : {total_time:.4f} sec")
        print("====================================")

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()