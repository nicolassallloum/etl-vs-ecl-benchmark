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

### 1) Start services
```bash
docker compose up -d

### 2) Setup Python env
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt