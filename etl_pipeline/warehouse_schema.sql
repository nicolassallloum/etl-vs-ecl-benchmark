DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
  customer_id BIGINT PRIMARY KEY,
  full_name   TEXT NOT NULL,
  country     TEXT NOT NULL,
  risk_level  TEXT NOT NULL
);

CREATE TABLE transactions (
  tx_id       BIGINT PRIMARY KEY,
  sender_id   BIGINT NOT NULL REFERENCES customers(customer_id),
  receiver_id BIGINT NOT NULL REFERENCES customers(customer_id),
  amount      NUMERIC(18,2) NOT NULL,
  tx_ts       TIMESTAMP NOT NULL
);

CREATE INDEX idx_tx_sender ON transactions(sender_id);
CREATE INDEX idx_tx_receiver ON transactions(receiver_id);
CREATE INDEX idx_cust_risk ON customers(risk_level);