-- Question: how many shipments were created on 30 September 2026?
SELECT count(*) AS shipments
FROM shipments
WHERE created_at BETWEEN '2026-09-30' AND '2026-09-30';
