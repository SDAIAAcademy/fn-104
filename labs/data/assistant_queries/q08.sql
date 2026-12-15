-- Question: what was City C6's (H08) seven-day moving average of deliveries on 13 October 2026, counting a day with no delivery as 0?
WITH daily AS (
  SELECT CAST(a.attempted_at AS DATE) AS day, count(*) AS delivered
  FROM delivery_attempts a JOIN shipments s USING (shipment_id)
  WHERE a.outcome = 'delivered' AND s.dest_hub = 'H08'
  GROUP BY 1
)
SELECT day, round(avg(delivered) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS avg7
FROM daily
QUALIFY day = DATE '2026-10-13';
