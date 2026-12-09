-- A PENDING transfers older than one hour
SELECT t.id, c.name aS customer_name, r.name AS recipient_name, t.amount, t.created_at
FROM transfers t
JOIN customers c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id
WHERE t.status = 'PENDING' AND t.created_at < CURRENT_TIMESTAMP - INTERVAL '1 hour';


-- B Totals by customer for this month
SELECT c.id, c.name, SUM(t.amount) AS total_amount, SUM(t.fee) AS total_fees
FROM customers c
JOIN transfers t ON t.customer_id = c.id
WHERE t.created_at >= DATE_TRUNC('month', CURRENT_DATE)
  AND t.created_at < DATE_TRUNC('month', CURRENT_DATE) + INTERVAL '1 month'
GROUP BY c.id, c.name
ORDER BY total_amount DESC;

-- C Customers who have never transferred money
SELECT c.id, c.name
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM transfers t WHERE t.customer_id = c.id);