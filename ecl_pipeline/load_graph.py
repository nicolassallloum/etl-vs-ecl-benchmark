import os
import time
import pandas as pd
from neo4j import GraphDatabase
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(ROOT, ".env"))

CUSTOMERS_CSV = os.path.join(ROOT, "data", "customers.csv")
TX_CSV = os.path.join(ROOT, "data", "transactions.csv")
MODEL_CYPHER = os.path.join(ROOT, "ecl_pipeline", "graph_model.cypher")


def execute_cypher_script(session, file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = []
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped.startswith("//"):
            lines.append(line)

    cleaned_script = "\n".join(lines)
    statements = [stmt.strip() for stmt in cleaned_script.split(";") if stmt.strip()]

    for stmt in statements:
        session.run(stmt)


def main(batch_size=250):

    total_start = time.perf_counter()

    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    pwd = os.getenv("NEO4J_PASS")

    print("🔗 Connecting to Neo4j...")
    driver = GraphDatabase.driver(uri, auth=(user, pwd))

    customers = pd.read_csv(CUSTOMERS_CSV)
    tx = pd.read_csv(TX_CSV)

    try:
        with driver.session() as session:

            print("🧹 Clearing existing graph data...")
            session.run("MATCH (n) DETACH DELETE n")

            print("🧱 Applying graph model constraints & indexes...")
            execute_cypher_script(session, MODEL_CYPHER)

            # -------------------------
            # Load Customers
            # -------------------------
            print("⬆️ Loading Customer nodes...")
            start_customers = time.perf_counter()

            query_customers = """
            UNWIND $rows AS row
            MERGE (c:Customer {customer_id: row.customer_id})
            SET c.full_name = row.full_name,
                c.country   = row.country,
                c.risk      = row.risk_level
            """

            customer_rows = customers.to_dict("records")

            for i in range(0, len(customer_rows), batch_size):
                batch = customer_rows[i:i + batch_size]
                session.run(query_customers, rows=batch)

            customers_time = time.perf_counter() - start_customers

            print(f"   ✔ Loaded {len(customer_rows)} customers")

            # -------------------------
            # Load Relationships
            # -------------------------
            print("🔗 Creating TRANSFERRED_TO relationships...")
            start_tx = time.perf_counter()

            query_tx = """
            UNWIND $rows AS row
            MATCH (s:Customer {customer_id: row.sender_id})
            MATCH (r:Customer {customer_id: row.receiver_id})
            MERGE (s)-[t:TRANSFERRED_TO {tx_id: row.tx_id}]->(r)
            SET t.amount = row.amount
            """

            tx_rows = tx.to_dict("records")

            for i in range(0, len(tx_rows), batch_size):
                batch = tx_rows[i:i + batch_size]
                session.run(query_tx, rows=batch)

            tx_time = time.perf_counter() - start_tx

            total_time = time.perf_counter() - total_start

            print(f"   ✔ Created {len(tx_rows)} relationships")

            print("\n✅ Neo4j ECL load complete.")
            print("====================================")
            print(f"Customers load time        : {customers_time:.4f} sec")
            print(f"Relationships load time    : {tx_time:.4f} sec")
            print(f"Total ECL process time     : {total_time:.4f} sec")
            print("====================================")

    finally:
        driver.close()


if __name__ == "__main__":
    main()