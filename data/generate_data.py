import os
import numpy as np
import pandas as pd

OUT_DIR = os.path.dirname(__file__)
CUSTOMERS_CSV = os.path.join(OUT_DIR, "customers.csv")
TX_CSV = os.path.join(OUT_DIR, "transactions.csv")

def main(
    n_customers=500000,
    n_transactions=1500000,
    seed=42,
    high_risk_ratio=0.01
):
    rng = np.random.default_rng(seed)

    customer_ids = np.arange(1, n_customers + 1)

    # Risk levels
    risk = np.array(["LOW"] * n_customers, dtype=object)
    high_count = max(1, int(n_customers * high_risk_ratio))
    high_risk_customers = rng.choice(customer_ids, size=high_count, replace=False)
    risk[high_risk_customers - 1] = "HIGH"

    # Add some MEDIUM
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

    # Transactions: directed graph edges
    senders = rng.choice(customer_ids, size=n_transactions, replace=True)
    receivers = rng.choice(customer_ids, size=n_transactions, replace=True)

    # Prevent self transfer
    mask = senders == receivers
    while mask.any():
        receivers[mask] = rng.choice(customer_ids, size=mask.sum(), replace=True)
        mask = senders == receivers

    amounts = rng.lognormal(mean=3.2, sigma=0.6, size=n_transactions).round(2)  # realistic-ish
    tx = pd.DataFrame({
        "tx_id": np.arange(1, n_transactions + 1),
        "sender_id": senders,
        "receiver_id": receivers,
        "amount": amounts,
        "tx_ts": pd.Timestamp.utcnow().floor("s")
    })

    customers.to_csv(CUSTOMERS_CSV, index=False)
    tx.to_csv(TX_CSV, index=False)

    print("✅ Generated:")
    print(f" - {CUSTOMERS_CSV} ({len(customers)} rows)")
    print(f" - {TX_CSV} ({len(tx)} rows)")
    print(f" - HIGH risk customers: {high_count}")

if __name__ == "__main__":
    main()