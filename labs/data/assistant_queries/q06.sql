-- Question: how many couriers work at each hub on 31 October 2026?
SELECT hub_id, count(*) AS couriers
FROM couriers
GROUP BY hub_id
ORDER BY hub_id;
