-- Question: how many shipments did each destination hub receive in September 2026, cancelled ones included?
SELECT dest_hub, count(*) AS shipments
FROM shipments
WHERE created_at >= DATE '2026-09-01' AND created_at < DATE '2026-10-01'
GROUP BY dest_hub
ORDER BY dest_hub;
