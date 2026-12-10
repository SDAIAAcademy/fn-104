-- Question: how many first attempts (in time order) failed, per hub?
SELECT s.dest_hub, count(*) AS failed_first
FROM delivery_attempts a JOIN shipments s USING (shipment_id)
WHERE a.attempt_no = 1 AND a.outcome = 'failed'
GROUP BY s.dest_hub
ORDER BY s.dest_hub;
