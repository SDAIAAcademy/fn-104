---
course: "SQL and Data Wrangling"
code: "FN-104"
version: "2027.7.2"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fn-104/slides/day2.html"
---

# SQL and Data Wrangling

## Day 2: Windows and checks

#### [day2#title] Windows and checks

*SDAIA Academy · SQL and Data Wrangling*

Day 2

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FN-104

#### [day2#review-day-1] A total that went up after a join

*Review of Day 1*

**Question:** A query sums `shipments.fee_sar` after joining shipments to couriers through the attempts. The total is above the shipments' own sum. Which check comes first?

- A. Compare the joined row count with the shipments' row count
- B. Round the fees before summing them
- C. Replace NULL fees with 0
- D. Add DISTINCT to the SELECT

#### [day2#agenda] Windows and checks

*Today*

- **Session 1 · Ranking and top-N**: A window function computes over related rows without collapsing them, and ties decide top-N
- **Session 2 · Change over time**: LAG compares a row with an earlier one, and a frame over missing days averages the wrong days
- **Session 3 · Sequences of events**: Order events by their time, not by a counter, and pick the first or last of each sequence
- **Session 4 · Testing queries**: A query that runs is not a query that is right: test it against answers checked by hand

### Session 1: Ranking and top-N

#### [day2#s1] Ranking and top-N

*Session 1*

- Write a window with PARTITION BY and ORDER BY
- Choose ROW_NUMBER, RANK or DENSE_RANK for a top-N with ties
- Filter on a window result with a subquery or QUALIFY

Course map: Day 2 of 4, session 1 of 4

#### [day2#window-keeps-rows] Compute over related rows, and keep every row

*Values beside every row*

- **GROUP BY.** 48 routes become 8 rows, one per hub. The routes are gone.
- **`OVER (PARTITION BY ...)`.** 48 routes stay 48 rows. Each gets a value computed over its hub: a rank, a total, a previous value. This is a window function.

```sql
-- file: sql
SELECT dest_hub, route_id, hours,
       avg(hours) OVER (PARTITION BY dest_hub) AS hub_avg
FROM route_hours;
```

#### [day2#partition-and-order] PARTITION BY says which rows belong together; ORDER BY says in which order

*The parts of a window*

| Part | Question it answers | In the case |
| --- | --- | --- |
| `PARTITION BY` | which rows are compared with each other: each group is a partition | the routes of one hub |
| `ORDER BY` | in which order the function walks them | slowest first: `hours DESC` |
| frame | which rows around the current one count | Session 2 |

Without `PARTITION BY` the whole table is one partition; without `ORDER BY` a ranking has nothing to rank by.

#### [day2#route-hours] City C3 North's routes take from 33 to 43 hours on average

*The routes of one hub*

| Item | Value |
| --- | --- |
| H03-R3 | 42.9 h |
| H03-R2 | 39.1 h |
| H03-R4 | 36.8 h |
| H03-R6 | 36.8 h |
| H03-R5 | 34.6 h |
| H03-R1 | 33.0 h |

Average hours from creation to the delivered attempt, rounded to one decimal as the lead's screen shows them.

#### [day2#three-ranking-functions] Three ranking functions, three answers to a tie

*Ties*

| route | hours | row_number | rank | dense_rank |
| --- | --- | --- | --- | --- |
| H03-R2 | 39.1 | 2 | 2 | 2 |
| H03-R4 | 36.8 | 3 | 3 | 3 |
| H03-R6 | 36.8 | 4 | 3 | 3 |
| H03-R5 | 34.6 | 5 | 5 | 4 |

**row_number** breaks the tie arbitrarily; **rank** shares the place and skips the next; **dense_rank** shares it and does not skip.

#### [day2#filter-on-window] Filter on a window in an outer query, or with QUALIFY

*Keeping the first few of each hub*

```sql
-- file: standard SQL
WITH ranked AS (
  SELECT *, rank() OVER (
    PARTITION BY dest_hub
    ORDER BY hours DESC) AS rnk
  FROM route_hours)
SELECT * FROM ranked
WHERE rnk <= 3;
```

```sql
-- file: DuckDB
SELECT *,
  rank() OVER (
    PARTITION BY dest_hub
    ORDER BY hours DESC) AS rnk
FROM route_hours
QUALIFY rnk <= 3;
```

The first N rows of each partition make a top-N list. A window is computed after WHERE, so WHERE cannot see it; QUALIFY is to windows what HAVING is to groups.

#### [day2#tie-rule] Write the tie rule down: keep both, or break the tie on purpose

*Decide before the screen does*

- **Keep both.** `rank() <= 3`. The list can have four routes. Honest when the screen has room.
- **Break it on purpose.** `ORDER BY hours DESC, shipments DESC, route_id`. A stated second key, then a unique last key.

> **What goes wrong.** A row_number with no tie-breaker gives a top three that changes between runs, and nobody can explain why.

#### [day2#checkpoint-1] Which ranking keeps the screen honest?

*Checkpoint*

**Question:** The hub performance lead's screen shows the three slowest routes per hub. In one hub two routes tie for third; in another, two tie for first. He wants every route that has fewer than three routes slower than it, and nothing that depends on luck.

- A. row_number() <= 3
- B. dense_rank() <= 3, to be safe
- C. rank() <= 3
- D. WHERE rank() <= 3

#### [day2#lab-2-1] The three slowest routes per hub

Lab 2.1 · 25 min

Rank the routes of each hub by average delivery hours, take the three slowest with a ranking window, find the tie that ROW_NUMBER hides, and state the rule for ties.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_1_slowest_routes.ipynb)

- [ ] Average delivery hours per route (5 min)
- [ ] The three slowest per hub with ROW_NUMBER (6 min)
- [ ] RANK and DENSE_RANK: find the tie (7 min)
- [ ] The same answer with QUALIFY, and the tie rule (7 min)
- [ ] ✱ Stretch: The slowest route per region, not per hub

### Session 2: Change over time

#### [day2#s2] Change over time

*Session 2*

- Compute change from the previous period with LAG
- Build a calendar spine so every day has a row
- Choose a ROWS or RANGE frame for a moving average

Course map: Day 2 of 4, session 2 of 4

#### [day2#lag-and-lead] LAG reads the previous row of the partition; LEAD reads the next

*Looking back and ahead*

```sql
-- file: Lab 2.2 · weekly
SELECT dest_hub, week, delivered,
  lag(delivered) OVER (
    PARTITION BY dest_hub ORDER BY week) AS prev,
  round(100.0 * (delivered - prev) / prev, 1)
    AS change_pct
FROM weekly;
```

- The first row of each hub has no previous row: **lag gives NULL**
- NULL is the honest change for the first week; 0 would be a claim
- lag(x, 4) reads four rows back: the same week a month ago

#### [day2#city-c6-weeks] City C6, three weeks of deliveries

*A change from one week to the next*

- **96** week of 28 September
- **70** week of 5 October
- **100** week of 12 October

Down 27%, then up 43%: a closed day pushed its deliveries into the next week. A week-on-week chart shows a fall and a rebound that are one event.

#### [day2#missing-day-no-row] A day with no deliveries has no row, so it cannot be seen or averaged

*The row that is not there*

| day | H08 delivered |
| --- | --- |
| 2026-10-05 | 7 |
| 2026-10-06 | 10 |
| 2026-10-08 | 15 |
| 2026-10-09 | 18 |

- GROUP BY makes groups from rows that exist
- City C6 has 90 rows in the 91 days from 2 August; 7 October is missing
- Nothing in the result says a day is missing: you must look for it

#### [day2#calendar-spine] A calendar spine gives every hub a row for every day

*The fix*

```sql
-- file: Lab 2.2 · spine
WITH days AS (
  SELECT CAST(d AS DATE) AS day
  FROM generate_series(DATE '2026-08-03', DATE '2026-10-31', INTERVAL 1 DAY) t(d)),
grid AS (SELECT h.hub_id AS dest_hub, days.day FROM hubs h CROSS JOIN days)
SELECT g.dest_hub, g.day, coalesce(d.delivered, 0) AS delivered
FROM grid g LEFT JOIN daily d USING (dest_hub, day);
```

8 hubs times 90 days is 720 rows. A cross join pairs every row of one table with every row of the other: here every hub with every day, the one many-to-many join you want.

#### [day2#rows-frame] ROWS BETWEEN 6 PRECEDING counts rows, not days

*Frames*

A 7-day moving average averages each day with the six before it.

| City C6, 13 October | 7-day average | Days it covers |
| --- | --- | --- |
| table with the gap | 12.57 | 6 to 13 October, eight days |
| calendar spine | 11.14 | 7 to 13 October, seven days with a 0 |

> **Two fixes.** Average over the spine with a ROWS frame, or use `RANGE BETWEEN INTERVAL 6 DAY PRECEDING AND CURRENT ROW` and divide the sum by seven.

#### [day2#running-total] A running total sums from the first row to the current one

*Totals to date*

```sql
-- file: sql
sum(cod_sar) OVER (
  PARTITION BY courier_id
  ORDER BY day)          -- frame not written
AS to_date
```

| day | cod_sar | default | ROWS |
| --- | --- | --- | --- |
| 1 Oct | 50 | 50 | 50 |
| 2 Oct | 30 | 100 | 80 |
| 2 Oct | 20 | 100 | 100 |
| 3 Oct | 40 | 140 | 140 |

> **Rule.** By default, tied rows share one value. Write the frame (`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`) and order by something unique.

#### [day2#checkpoint-2] What does this moving average cover?

*Checkpoint*

**Question:** A hub has no row for Friday. On the following Thursday, `avg(delivered) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` averages which days?

- A. The seven days from Friday to Thursday, with Friday as 0
- B. The eight days from Thursday to Thursday, minus the missing Friday
- C. Only the six days after the gap
- D. The seven days, with Friday filled from its neighbours

#### [day2#lab-2-2] Week on week, seven days at a time

Lab 2.2 · 25 min

Count deliveries per hub and day, find the day City C6 has no row, compute a seven-day moving average on a calendar spine, and compute week-on-week change with LAG.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_2_week_on_week.ipynb)

- [ ] Deliveries per hub and day (5 min)
- [ ] Find the missing day with a calendar spine (6 min)
- [ ] A seven-day moving average, with and without the spine (7 min)
- [ ] Weekly totals and week-on-week change (7 min)
- [ ] ✱ Stretch: The same moving average with a RANGE frame of seven days

### Session 3: Sequences of events

#### [day2#s3] Sequences of events

*Session 3*

- Number events within a group by time
- Take the first and last event of each sequence
- Measure the gap between consecutive events with LEAD

Course map: Day 2 of 4, session 3 of 4

#### [day2#events-in-order] Number events by when they happened, inside each shipment

*Sequences*

```sql
-- file: Lab 2.3 · numbered
SELECT a.*,
       row_number() OVER (PARTITION BY shipment_id
                          ORDER BY attempted_at, attempt_id) AS seq
FROM delivery_attempts a;
```

- **PARTITION BY shipment_id**: each shipment is its own sequence
- **ORDER BY attempted_at**: the time is what happened
- **attempt_id** last: a unique tie-breaker, so the numbering repeats exactly

#### [day2#counter-disagrees] For 93 shipments the attempt counter disagrees with the clock

*A counter against the clock*

| attempt_no | seq | outcome |
| --- | --- | --- |
| 2 | 1 | failed |
| 1 | 2 | delivered |

- **What happened.** The scanner app restarted its counter for a few shipments. `attempt_no = 1` then points at the second knock.

A counter written by an application is a claim. A timestamp is closer to the event. Check one against the other before trusting either.

#### [day2#failed-first-by-hub] City C1 fails a quarter of its first attempts; City C5 North under 12 percent

*First attempts that failed*

| Item | Value |
| --- | --- |
| City C1 (H07) | 25.8% |
| City C6 (H08) | 23.1% |
| City C3 South (H04) | 19.5% |
| City C3 North (H03) | 16.9% |
| City C5 North (H01) | 11.7% |

2,849 failed first attempts in time order. Counted with `attempt_no = 1` the total is 2,782: every hub is undercounted.

#### [day2#first-and-last] First, last and next all come from the same ordering

*One window, several questions*

| Question | Expression |
| --- | --- |
| the first attempt | `WHERE seq = 1` |
| the last attempt | `QUALIFY seq = max(seq) OVER (PARTITION BY shipment_id)` |
| the time of the next attempt | `lead(attempted_at) OVER (PARTITION BY shipment_id ORDER BY attempted_at, attempt_id)` |
| the outcome of the first | `first_value(outcome) OVER (...)` |

#### [day2#retry-wait] The wait between a failed first knock and the second

*The next event in a sequence*

- **2,849** failed first attempts
- **2,816** had a second attempt
- **26 h** average wait, every hub within an hour of it

The 33 without a second attempt were still in transit at the export: lead() returns NULL for them, and they stay out of the average.

#### [day2#checkpoint-3] Which attempt is the first?

*Checkpoint*

**Question:** A shipment has two attempts. The one with `attempt_no = 1` was scanned a day after the one with `attempt_no = 2`. You count failed first attempts. Which row is the first?

- A. The one with attempt_no = 1
- B. Neither: drop the shipment from the count
- C. The one with the larger attempt_id
- D. The one scanned earlier, numbered by attempted_at

#### [day2#lab-2-3] Attempts in order

Lab 2.3 · 25 min

Number each shipment's delivery attempts by time, find the shipments whose attempt counter disagrees, count failed first attempts by hub, and measure the wait before a second attempt.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_3_attempt_sequences.ipynb)

- [ ] Number the attempts by time and compare with attempt_no (6 min)
- [ ] The first attempt of each shipment (6 min)
- [ ] Failed first attempts by hub (7 min)
- [ ] Hours between the first and second attempt (6 min)
- [ ] ✱ Stretch: Does the last attempt agree with the shipment's status?

### Session 4: Testing queries

#### [day2#s4] Testing queries

*Session 4*

- Compare a query result with a known answer, ignoring row order
- Classify a faulty query by the kind of fault
- Record each fault and its fix in a log

Course map: Day 2 of 4, session 4 of 4

#### [day2#runs-is-not-right] A query that runs is not a query that is right

*Testing queries*

- **A known answer.** A result checked by hand, by a second query written another way, or by a total from another system.
- **A tiny case.** Five rows you made yourself, where you know the answer before you run it.
- **An invariant.** Something that must hold: the left join adds exactly the untried shipments; the total equals the shipments' sum.

#### [day2#assistant-queries] Ten queries from a chat assistant, tested

*Queries an assistant wrote*

**Colleague:** Fee revenue per hub from shipments delivered in September?

**Assistant (weak example):** Here is a query that joins shipments to their delivery attempts and sums the fee for delivered ones.

**6 of 10** failed against the hand-checked answers

- **Plausible, every one.** All ten ran: no error, believable numbers, tidy SQL.

#### [day2#compare-results] Compare as sets: same columns, same rows in any order, numbers to two decimals

*Comparing two results*

> **Recap.** A Python function (`def`) takes inputs and returns a value; here, whether two results match and, if not, why.

```python
# file: Lab 2.4 · same
def same(got, exp):
    if list(got.columns) != list(exp.columns):
        return False, "columns differ"
    if len(got) != len(exp):
        return False, f"{len(got)} rows instead of {len(exp)}"
    g, e = normalise(got), normalise(exp)   # sort rows, round numbers
    diff = (g != e).any(axis=1)
    return (not diff.any(), "" if not diff.any() else f"row {diff.idxmax()} differs")
```

Row order is not part of a result unless the query says ORDER BY; rounding noise is not a fault.

#### [day2#fault-classes] Six faults, six classes from these two days

*Six kinds of fault*

| Query | Class | Got | Hand-checked |
| --- | --- | --- | --- |
| q02 revenue | fan-out | 39,450.24 | 33,411.96 (H01) |
| q03 not refused | NULL comparison | 3,543 | 19,773 |
| q04 one day | date range | 0 | 206 |
| q06 couriers | wrong grain | 13 | 12 (H01) |
| q08 moving average | missing rows in a window | 12.57 | 11.14 |
| q09 first attempts | untrusted column | 369 | 379 (H01) |

#### [day2#fault-log] Log each fault with its class, its cause and the fixed query

*The record*

| query | class | cause |
| --- | --- | --- |
| q04 | date range | BETWEEN two equal dates keeps only midnight |
| q06 | wrong grain | counts stints, including ended ones |

- The class tells the team what to test next time
- The fixed query is tested again against the same answer
- The log is part of the capstone's documentation

#### [day2#checkpoint-4] Is this query right?

*Checkpoint*

**Question:** `SELECT count(*) FROM shipments WHERE created_at BETWEEN '2026-09-30' AND '2026-09-30'` returns 0. `created_at` is a timestamp. What is the fault?

- A. The range holds only the midnight instant of 30 September
- B. The string must be written as DATE '2026-09-30'
- C. BETWEEN leaves out both ends of the range
- D. No shipment was created that day

#### [day2#lab-2-4] Ten queries on trial

Lab 2.4 · 25 min

Test ten queries said to be written by a chat assistant against hand-checked answers, write a comparison that ignores row order and rounding, and record each fault with its class and fix.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_4_test_queries.ipynb)

- [ ] Load the ten queries and the hand-checked answers (4 min)
- [ ] Write a comparison that ignores order and rounding (7 min)
- [ ] Run the tests and list the failures (4 min)
- [ ] Classify each fault and fix the query (10 min)
- [ ] ✱ Stretch: A five-row test table that exposes the fan-out on purpose

#### [day2#twenty-questions] Twenty questions from operations, one query file, sixteen to match

*Your evidence for two days of SQL*

- `labs/twenty_questions.sql` lists the twenty questions; each names the lab that taught its idea
- One query per question, standing alone, with no date typed in by hand
- The checker compares each result with a reference: **sixteen of twenty** is the evidence for this outcome
- The assessor reruns your file on a database you have not seen

```bash
# file: terminal, from labs/
uv run python _tools/check_twenty.py
# Q01  ✅
# ...
# Q05  ❌  1 rows instead of 8
# ...
# 17 of 20 match the reference results
```

#### [day2#wrap-up] Three things to keep

*Day 2 · wrap-up*

- **Windows keep rows.** PARTITION BY groups, ORDER BY orders, and ties need a rule: rank keeps them, row_number hides them.
- **Missing rows hide.** A closed day has no row. Build a calendar spine before a moving average or a week-on-week change.
- **Test against an answer.** Six of ten plausible queries were wrong. Compare with a hand-checked result and log the class of each fault.

#### [day2#next] Wrangle with dataframes

*Tomorrow · Day 3*

From clean database tables to raw exports: monthly files with day-first dates, lost leading zeros, duplicates and gaps. You load them with explicit types, clean them with a log, reshape a hand-kept sheet, and write one step in SQL and in pandas. An assistant may tutor from tomorrow.
