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


## Scaled Benchmark (50K Customers / 500K Transactions)

Fraud detection within 1–3 hops of HIGH-risk customers.

| Engine | Approach | Rows | Execution Time |
|--------|----------|------|----------------|
| PostgreSQL | Recursive CTE (JOIN-based traversal) | 150,749 | 17.80 sec |
| Neo4j | Native Graph Traversal | 150,749 | 4.64 sec |

### Observation

At scale, Neo4j graph traversal was approximately **3.8x faster** than recursive relational traversal.

This demonstrates that:

- Relational databases are excellent for structured analytics.
- Graph databases excel at deep relationship traversal and network intelligence.


## Large Scale Benchmark (1M Customers / 3M Transactions)

Fraud detection within 1–3 hops from HIGH-risk customers.

### Load Performance

| Engine | Total Load Time |
|--------|----------------|
| PostgreSQL (ETL) | 270.83 sec |
| Neo4j (ECL) | 886.25 sec |

Observation:
Relational ingestion using COPY is ~3.3x faster than graph ingestion.

---

### Query Performance

| Engine | Query Time | Rows |
|--------|-----------|------|
| PostgreSQL (Recursive CTE) | 116.30 sec | 301,487 |
| Neo4j (Graph Traversal) | 22.99 sec | 301,487 |

Observation:
Graph traversal is ~5x faster for recursive fraud detection logic.

---

### Architectural Insight

- ETL pipelines are optimal for structured reporting & aggregation.
- ECL (Graph) architectures are optimal for relationship-heavy analytics (fraud, AML, KYC networks, blockchain intelligence).