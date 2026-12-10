-- Question: what was the fee revenue per hub from shipments delivered in September 2026 (by creation date)?
SELECT s.dest_hub, sum(s.fee_sar) AS revenue
FROM shipments s
JOIN delivery_attempts a ON a.shipment_id = s.shipment_id
WHERE s.status = 'delivered'
  AND s.created_at >= DATE '2026-09-01' AND s.created_at < DATE '2026-10-01'
GROUP BY s.dest_hub
ORDER BY s.dest_hub;
