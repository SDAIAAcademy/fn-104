-- Question: how much cash on delivery was collected on shipments delivered in October 2026?
SELECT sum(s.cod_amount_sar) AS cod_collected
FROM shipments s
WHERE s.payment = 'cod'
  AND EXISTS (SELECT 1 FROM delivery_attempts a
              WHERE a.shipment_id = s.shipment_id AND a.outcome = 'delivered'
                AND a.attempted_at >= TIMESTAMP '2026-10-01' AND a.attempted_at < TIMESTAMP '2026-11-01');
