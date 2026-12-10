-- Question: which route of each hub had the most shipments over the three months?
SELECT dest_hub, route_id, shipments
FROM (
  SELECT dest_hub, route_id, count(*) AS shipments,
         row_number() OVER (PARTITION BY dest_hub ORDER BY count(*) DESC) AS rn
  FROM shipments
  GROUP BY dest_hub, route_id
) t
WHERE rn = 1
ORDER BY dest_hub;
