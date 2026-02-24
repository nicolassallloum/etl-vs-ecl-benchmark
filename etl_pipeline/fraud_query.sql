-- Find customers that can reach a HIGH risk customer within 1..3 transfer hops
WITH RECURSIVE network AS (
    SELECT t.sender_id AS origin_sender,
           t.receiver_id AS current_receiver,
           1 AS level
    FROM transactions t

    UNION ALL

    SELECT n.origin_sender,
           t.receiver_id,
           n.level + 1
    FROM network n
    JOIN transactions t
      ON n.current_receiver = t.sender_id
    WHERE n.level < 3
)
SELECT DISTINCT n.origin_sender AS customer_id
FROM network n
JOIN customers c
  ON c.customer_id = n.current_receiver
WHERE c.risk_level = 'HIGH'
ORDER BY customer_id
LIMIT 50;