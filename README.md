# ETL vs ECL Benchmark (PostgreSQL vs Neo4j)

This project compares:
- **ETL (Extract → Transform → Load)** into **PostgreSQL**
- **ECL (Extract → Context → Link)** into **Neo4j**

## Use Case
Detect customers connected to **HIGH-risk** customers within **1..3** transfer hops.

## Stack
- Python
- PostgreSQL (ETL)
- Neo4j (ECL)
- Docker Compose

## How to Run (in order)


---

# ✅ 16) Run Order Summary (Copy this and follow)

```bash
# 1) start docker
docker compose up -d

# 2) python env
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3) generate data
python data/generate_data.py

# 4) ETL (Postgres)
python etl_pipeline/load_etl.py
python etl_pipeline/benchmark_etl.py

# 5) ECL (Neo4j)
python ecl_pipeline/load_graph.py
python ecl_pipeline/benchmark_ecl.py