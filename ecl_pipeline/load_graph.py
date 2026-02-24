import os
import pandas as pd
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

ROOT = os.path.dirname(os.path.dirname(__file__))
CUSTOMERS_CSV = os.path.join(ROOT, "data", "customers.csv")
TX_CSV = os.path.join(ROOT, "data", "transactions.csv")
MODEL_CYPHER = os.path.join(ROOT, "ecl_pipeline", "graph_model.cypher")


def execute_cypher_script(session, file_path):
    """
    Executes a full cypher file.
    Splits statements safely by semicolon.
    Removes comment-only lines.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Remove full-line comments
    lines = []
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped.startswith("//"):
            lines.append(line)

    cleaned_script = "\n".join(lines)

    # Split by semicolon
    statements = [stmt.strip() for stmt in cleaned_script.split(";") if stmt.strip()]

    for stmt in statements:
        session.run(stmt)


def main(batch_size=2000):
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    pwd = os.getenv("NEO4J_PASS")

    if not all([uri, user, pwd]):
        raise ValueError("❌ Missing Neo4j environment variables in .env file")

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
            # Load Customer Nodes
            # -------------------------
            print("⬆️ Loading Customer nodes...")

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

            print(f"   ✔ Loaded {len(customer_rows)} customers")

            # -------------------------
            # Create Relationships
            # -------------------------
            print("🔗 Creating TRANSFERRED_TO relationships...")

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

            print(f"   ✔ Created {len(tx_rows)} relationships")

            print("✅ Neo4j ECL load complete.")

    finally:
        driver.close()


if __name__ == "__main__":
    main()