import os, time
import psycopg2
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(ROOT, ".env"))

ROOT = os.path.dirname(os.path.dirname(__file__))
QUERY_SQL = os.path.join(ROOT, "etl_pipeline", "fraud_query.sql")

def main():
    with open(QUERY_SQL, "r", encoding="utf-8") as f:
        sql = f.read()

    conn = psycopg2.connect(
        host=os.getenv("PG_HOST"),
        port=int(os.getenv("PG_PORT")),
        dbname=os.getenv("PG_DB"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASS"),
    )

    try:
        with conn.cursor() as cur:
            # Warm-up
            cur.execute("SELECT 1;")
            conn.commit()

            start = time.perf_counter()
            cur.execute(sql)
            rows = cur.fetchall()
            elapsed = time.perf_counter() - start

            print("🔵 ETL(Postgres) Fraud Query Result:")
            print(f" - rows returned: {len(rows)}")
            print(f" - execution time: {elapsed:.6f} sec")
            if rows:
                print(" - sample customer_ids:", [r[0] for r in rows[:10]])
    finally:
        conn.close()

if __name__ == "__main__":
    main()