import os
import pandas as pd
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

ROOT = os.path.dirname(os.path.dirname(__file__))
CUSTOMERS_CSV = os.path.join(ROOT, "data", "customers.csv")
TX_CSV = os.path.join(ROOT, "data", "transactions.csv")
MODEL_CYPHER = os.path.join(ROOT, "ecl_pipeline", "graph_model.cypher")

def main(batch_size=2000):
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    pwd = os.getenv("NEO4J_PASS")

    customers = pd.read_csv(CUSTOMERS_CSV)
    tx = pd.read_csv(TX_CSV)

    driver = GraphDatabase.driver(uri, auth=(user, pwd))
    try:
        with driver.session() as session:
            # Apply constraints / indexes
            with open(MODEL_CYPHER, "r", encoding="utf-8") as f:
                cy = [line.strip() for line in f.readlines() if line.strip()]
            print("🧱 Applying graph model constraints...")
            for stmt in cy:
                session.run(stmt)

            # Clear graph (for reruns)
            print("🧹 Clearing existing graph data...")
            session.run("MATCH (n) DETACH DELETE n")

            # Re-apply constraints after delete
            for stmt in cy:
                session.run(stmt)

            print("⬆️ Loading customers nodes...")
            q_customer = """
            UNWIND $rows AS row
            MERGE (c:Customer {customer_id: row.customer_id})
            SET c.full_name = row.full_name,
                c.country   = row.country,
                c.risk      = row.risk_level;
            """
            rows = customers.to_dict("records")
            for i in range(0, len(rows), batch_size):
                session.run(q_customer, rows=rows[i:i+batch_size])

            print("🔗 Linking transactions relationships...")
            q_tx = """
            UNWIND $rows AS row
            MATCH (s:Customer {customer_id: row.sender_id})
            MATCH (r:Customer {customer_id: row.receiver_id})
            MERGE (s)-[t:TRANSFERRED_TO {tx_id: row.tx_id}]->(r)
            SET t.amount = row.amount;
            """
            tx_rows = tx.to_dict("records")
            for i in range(0, len(tx_rows), batch_size):
                session.run(q_tx, rows=tx_rows[i:i+batch_size])

            print("✅ Neo4j ECL load complete.")
    finally:
        driver.close()

if __name__ == "__main__":
    main()