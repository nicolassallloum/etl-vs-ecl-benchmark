import os
import time
import numpy as np
import pandas as pd

OUT_DIR = os.path.dirname(__file__)
CUSTOMERS_CSV = os.path.join(OUT_DIR, "customers.csv")
TX_CSV = os.path.join(OUT_DIR, "transactions.csv")

def main(
    n_customers=1000000,
    n_transactions=3000000,
    seed=42,
    high_risk_ratio=0.01
):
    total_start = time.perf_counter()
    rng = np.random.default_rng(seed)

    print("📊 Generating Customers...")
    start_customers = time.perf_counter()

    customer_ids = np.arange(1, n_customers + 1)

    risk = np.array(["LOW"] * n_customers, dtype=object)
    high_count = max(1, int(n_customers * high_risk_ratio))
    high_risk_customers = rng.choice(customer_ids, size=high_count, replace=False)
    risk[high_risk_customers - 1] = "HIGH"

    medium_count = int(n_customers * 0.15)
    remaining = np.setdiff1d(customer_ids, high_risk_customers)
    medium_customers = rng.choice(remaining, size=medium_count, replace=False)
    risk[medium_customers - 1] = "MEDIUM"

    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "full_name": [f"Customer {i}" for i in customer_ids],
        "country": rng.choice(["LB", "AE", "FR", "DE", "US"], size=n_customers, replace=True),
        "risk_level": risk
    })

    customers_time = time.perf_counter() - start_customers

    print("🔗 Generating Transactions...")
    start_tx = time.perf_counter()

    senders = rng.choice(customer_ids, size=n_transactions, replace=True)
    receivers = rng.choice(customer_ids, size=n_transactions, replace=True)

    mask = senders == receivers
    while mask.any():
        receivers[mask] = rng.choice(customer_ids, size=mask.sum(), replace=True)
        mask = senders == receivers

    amounts = rng.lognormal(mean=3.2, sigma=0.6, size=n_transactions).round(2)

    tx = pd.DataFrame({
        "tx_id": np.arange(1, n_transactions + 1),
        "sender_id": senders,
        "receiver_id": receivers,
        "amount": amounts,
        "tx_ts": pd.Timestamp.utcnow().floor("s")
    })

    tx_time = time.perf_counter() - start_tx

    print("💾 Writing CSV files...")
    start_write = time.perf_counter()

    customers.to_csv(CUSTOMERS_CSV, index=False)
    tx.to_csv(TX_CSV, index=False)

    write_time = time.perf_counter() - start_write
    total_time = time.perf_counter() - total_start

    print("\n✅ Data Generation Complete")
    print("==========================================")
    print(f"Customers generated     : {n_customers:,}")
    print(f"Transactions generated  : {n_transactions:,}")
    print(f"HIGH risk customers     : {high_count:,}")
    print("------------------------------------------")
    print(f"Customers gen time      : {customers_time:.4f} sec")
    print(f"Transactions gen time   : {tx_time:.4f} sec")
    print(f"CSV write time          : {write_time:.4f} sec")
    print(f"Total generation time   : {total_time:.4f} sec")
    print("==========================================")

if __name__ == "__main__":
    main()