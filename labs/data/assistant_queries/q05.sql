-- Question: what is the average weight per service, over the shipments whose weight is known?
SELECT service, round(avg(weight_kg), 2) AS avg_kg
FROM shipments
GROUP BY service
ORDER BY service;
