-- The twenty questions of the operations team of a parcel courier company, the case organisation (the head of network operations), Days 1 and 2.
--
-- Write one query under each question, then score the file from labs/:
--     uv run python _tools/check_twenty.py
-- A result matches when it has the columns named here, in this order, and the same rows as the reference.
-- Row order, column names and differences below 0.01 do not matter. Sixteen of twenty is the evidence for
-- outcome LO2. Each query must stand alone (use WITH for its steps) and read only the six tables, with no date
-- typed in by hand: the assessor reruns the file on a database you have not seen.
-- AI off for your first attempt at each query, as in the labs. The lab in brackets teaches the idea.

-- Q01 [1.4] Shipments per destination hub, cancelled ones left out. Columns: dest_hub, shipments.


-- Q02 [1.2] How many delivery attempts were not refused, delivered attempts included? One number.


-- Q03 [1.2] The average cash amount of a cash-on-delivery shipment (payment = 'cod'), two decimals. One number.


-- Q04 [1.3] Shipments that no courier ever tried, counted by status. Columns: status, shipments.


-- Q05 [1.3] Fee revenue per destination hub from delivered shipments, each fee counted once.
--          Columns: dest_hub, revenue.


-- Q06 [1.1] Couriers working at each hub now (their open stint). Columns: hub_id, couriers.


-- Q07 [1.4] Delivered rate per hub: delivered over shipments that were not cancelled, in percent, one decimal.
--          Columns: dest_hub, delivered_pct.


-- Q08 [2.3] First-attempt success per hub: of the shipments that were tried, the percentage whose first attempt
--          in time order was delivered, one decimal. Columns: dest_hub, first_attempt_pct.


-- Q09 [1.4] Average days from creation to the delivered attempt, per hub, two decimals.
--          Columns: dest_hub, avg_days.


-- Q10 [1.4] Cash collected per hub: the cash amounts of cash-on-delivery shipments that have a delivered attempt.
--          Columns: dest_hub, cod_collected.


-- Q11 [1.4] Hubs where "address_not_found" is more than 25% of the failed attempts.
--          Columns: dest_hub, failed (all failed attempts of the hub), address_pct (one decimal).


-- Q12 [2.4] How many shipments were created on the last day that has a shipment? One number.


-- Q13 [2.1] Average hours from creation to the delivered attempt per route, one decimal.
--          Columns: dest_hub, route_id, hours.


-- Q14 [2.1] The three slowest routes of each hub by the hours of Q13 (already rounded), ties kept.
--          Columns: dest_hub, route_id, hours, rank.


-- Q15 [2.2] Deliveries per hub and day, with a row for every hub on every day from the first to the last day
--          that has a delivered attempt, and 0 where a hub delivered nothing. Columns: dest_hub, day, delivered.


-- Q16 [2.2] The seven-day moving average of City C6's (H08) deliveries over the days of Q15: each day with the six
--          calendar days before it (fewer at the start), two decimals. Columns: day, avg7.


-- Q17 [2.2] Deliveries per hub and week (weeks start on Monday; use the day of the delivered attempt), and the
--          change from the hub's previous week in percent, one decimal, NULL for a hub's first week.
--          Columns: dest_hub, week (the Monday, as a date), delivered, change_pct.


-- Q18 [2.3] How many shipments have an attempt whose attempt_no disagrees with its position in time order?
--          One number.


-- Q19 [2.3] First attempts in time order per hub, and how many of them failed.
--          Columns: dest_hub, first_attempts, failed.


-- Q20 [2.3] Per hub, the failed first attempts that were followed by another attempt, and the average hours to
--          that next attempt, one decimal. Columns: dest_hub, retried, avg_hours.

