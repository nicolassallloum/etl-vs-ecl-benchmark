// Constraints
CREATE CONSTRAINT customer_id_unique IF NOT EXISTS
FOR (c:Customer) REQUIRE c.customer_id IS UNIQUE;

// Index (optional)
CREATE INDEX customer_risk_idx IF NOT EXISTS
FOR (c:Customer) ON (c.risk);