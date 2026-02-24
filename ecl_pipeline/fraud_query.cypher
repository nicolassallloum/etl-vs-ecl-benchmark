// Find customers connected to HIGH risk within 1..3 hops
MATCH (c:Customer)-[:TRANSFERRED_TO*1..3]->(r:Customer {risk:'HIGH'})
RETURN DISTINCT c.customer_id AS customer_id
ORDER BY customer_id
LIMIT 50;