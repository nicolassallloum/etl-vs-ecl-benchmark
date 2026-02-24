import os, time
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

ROOT = os.path.dirname(os.path.dirname(__file__))
QUERY_CYPHER = os.path.join(ROOT, "ecl_pipeline", "fraud_query.cypher")

def main():
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    pwd = os.getenv("NEO4J_PASS")

    with open(QUERY_CYPHER, "r", encoding="utf-8") as f:
        cypher = f.read()

    driver = GraphDatabase.driver(uri, auth=(user, pwd))
    try:
        with driver.session() as session:
            # warm-up
            session.run("RETURN 1").consume()

            start = time.perf_counter()
            result = session.run(cypher)
            rows = [record["customer_id"] for record in result]
            elapsed = time.perf_counter() - start

            print("🟢 ECL(Neo4j) Fraud Query Result:")
            print(f" - rows returned: {len(rows)}")
            print(f" - execution time: {elapsed:.6f} sec")
            if rows:
                print(" - sample customer_ids:", rows[:10])
    finally:
        driver.close()

if __name__ == "__main__":
    main()