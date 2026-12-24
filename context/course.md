---
course: "SQL and Data Wrangling"
code: "FN-104"
version: "2027.7.3"
scope: "course"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fn-104/"
---

# SQL and Data Wrangling

Answer operations questions from data with tested SQL and clean dataframes, and show that every answer is right

Participants answer questions from data and show the answers are right. The case is a fictional courier company with synthetic shipments, hubs, couriers and delivery attempts. In an embedded analytical database they write joins, grouping and window functions, predicting each result first and catching fan-out and NULL errors. In a dataframe library they type, clean, reshape and join raw exports. At the boundary they handle delimited, JSON and columnar files, Arabic names normalised into matching keys, Hijri and Gregorian dates, time zones, and schema checks that stop a bad batch.

- **Audience:** Practitioners. Graduates and career changers entering the AI Engineering or Data Science track; computing and data graduates who pass the placement test skip the courses it covers.
- **Prerequisites:** FN-101 Python for Data and AI Work; Writes Python functions that read files and loop over records; Setup: a laptop CPU with uv, or Google Colab. No model, no key, no cloud account. Run 00_setup_check before Day 1 and the pre-work notebook 00_prework; see labs/README.md.
- **Case study:** A parcel courier company: A fictional courier company with eight hubs in six Saudi cities, delivering parcels to homes with prepaid and cash-on-delivery payment. Participants answer its operations team from six synthetic tables (hubs, routes, couriers, customers, shipments and delivery attempts, August to October 2026) and clean its raw exports: monthly dispatch files, a hand-kept hub sheet, a CRM in UTF-8 and a legacy billing file in a Windows Arabic code page, Hijri invoice dates, UTC scan times and daily batches. All data is synthetic and generated with a fixed seed, with planted problems that each lab finds.

## Outcomes

- LO1 (Awareness): Identify the grain and keys of each table and predict the row count of a join before running it, given a six-table courier schema
- LO2 (Applied): Implement SQL queries with joins, grouping, common table expressions and window functions that answer operational questions, given twenty questions from the courier's operations team
- LO3 (Applied): Prepare an analysis-ready table from raw exports with a dataframe library, handling types, missing values, duplicates, dates and reshaping, given three months of shipment exports with seeded defects
- LO4 (Applied): Apply Arabic text normalisation into matching keys, kept beside the written values, so that billing accounts and CRM customers match one to one, given names and phone numbers with letter variants, diacritics, elongation and Arabic-Indic digits
- LO5 (Applied): Configure schema and quality checks that reject or quarantine a bad batch with a reason, given a daily file with wrong types, out-of-range timestamps and duplicate keys
- LO6 (Awareness): Compare delimited, JSON Lines and columnar formats by size, read speed, types preserved and fitness for exchange, given the same shipment table written in three formats

## Day 1: Query with care

#### [day1#title] Query with care

*SDAIA Academy · SQL and Data Wrangling*

Day 1

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FN-104

#### [day1#four-days-one-courier] Four days of answering from data, and proving the answer right

*The course at a glance*

- **Day 1 · Query with care.** What one row means, missing values, combining tables, totals in steps.
- **Day 2 · Windows and checks.** Ranking, change over time, events in order, testing queries.
- **Day 3 · Wrangle with dataframes.** Raw files typed, cleaned and reshaped; one step done two ways.
- **Day 4 · Formats, text and validation.** File formats, matching Arabic names, Hijri dates and clocks, daily checks.

> **Day 5 · Capstone.** An operations brief on a new extract, then a live rerun on a batch you have not seen.

#### [day1#predict-then-run] Predict the result, then run the query, then explain the difference

*How this course works*

- **Predict first.** Write the row count or the number before you press run. A wrong prediction is where the learning is.
- **Prove it.** Every answer is checked: against a count, a second query, or a known result.
- **Log it.** Every dropped or changed row goes into a cleaning log that someone else can audit.

> **AI policy.** AI off for predictions and first attempts at query labs. A tutor on Days 3 and 4. In the capstone an assistant may write queries, each tested against a known answer.

#### [day1#courier-case] A parcel courier company: eight hubs, six cities, every parcel to a door

*One case study all week*

The case organisation, a fictional courier company (شركة توصيل طرود). Three months of generated data, August to October 2026: 16,987 shipments and 20,185 delivery attempts.

- **Head of network operations.** Owns the questions the team needs answered.
- **Hub performance lead.** Keeps a hand-made sheet and a revenue query.
- **Operations analyst.** Your role this week.

#### [day1#six-tables] Six tables, exported every night as they are

*The operations database*

| Table | Rows | What it is about |
| --- | --- | --- |
| `hubs` | 8 | the hubs and their cities |
| `routes` | 48 | six delivery routes per hub |
| `couriers` | 102 | the couriers and their hubs |
| `customers` | 4,000 | who receives parcels: names, phones |
| `shipments` | 16,987 | parcels, fees, cash on delivery (COD) |
| `delivery_attempts` | 20,185 | each knock on a door |

- **An embedded analytical database.** DuckDB runs inside the notebook: no server to install. SQLite would do the same job.
- **A fresh copy every lab.** `M.db()` loads the six tables into memory. Nothing you do can break the next lab.

#### [day1#setup-check] Run the setup check before the first lab

*Lab environment*

1. In **Google Colab**: open a lab from the course page; the first cell clones the course and installs what it needs.
2. On a laptop: install **uv**, then the commands on the right.
3. Run `00_setup_check.ipynb`. Every lab starts from a supplied reference state.

```bash
# file: terminal (local option)
git clone https://github.com/SDAIAAcademy/fn-104
cd fn-104/labs
uv sync
uv run jupyter lab
```

#### [day1#agenda] Query with care

*Today*

- **Session 1 · Grain, keys and cardinality**: What one row of each table means, its key, and how counting proves both
- **Session 2 · Filters and NULL**: WHERE keeps only TRUE rows, and NULL makes a comparison neither true nor false
- **Session 3 · Joins that do not double count**: Predict the row count of a join from the grain, and stop one-to-many joins from counting twice
- **Session 4 · Grouping and common table expressions**: GROUP BY, HAVING, conditional counts and common table expressions, one named step at a time

#### [day1#course-map] The course at a glance

*SQL and Data Wrangling*

### Session 1: Grain, keys and cardinality

#### [day1#s1] Grain, keys and cardinality

*Session 1*

- State the grain of a table as one sentence
- Confirm a key by comparing rows with distinct, non-null key values
- Find orphan rows with an anti join

Course map: Day 1 of 4, session 1 of 4

#### [day1#course-assumes] What this course assumes

*Refresher*

- SQL (Structured Query Language) asks a database for rows: SELECT names the columns, FROM the table, WHERE the rows to keep
- A NULL marks a missing value: the cell holds nothing, which is neither 0 nor empty text
- An aggregate such as count, sum or avg turns many rows into one value; with GROUP BY, one value per group

All three are practised in the pre-work notebook, 00_prework.

#### [day1#grain-is-a-sentence] What does one row of a table mean?

*The first question about any table*

- **shipments**: one row per shipment
- **delivery_attempts**: one row per knock on a door
- **routes**: one row per route of a hub
- That sentence is the table's grain. Write it **before** any query that sums, counts or combines tables

- **Why it comes first.** Every wrong total this week comes from a query that assumed a grain the table does not have.

#### [day1#key-names-the-grain] The key is the column, or the columns, the grain names

*Keys*

| Kind | What it is | At the courier company |
| --- | --- | --- |
| **Primary key** | unique, never NULL; one value per row | `shipment_id` in shipments |
| **Composite key** | two or more columns that are unique together | a courier and the day a stint began |
| **Foreign key** | points at the key of another table | `shipments.customer_id` to customers |

The database here declares none of them. A key you have not counted is a belief.

#### [day1#counting-proves-a-key] A key holds when rows equal distinct values and no value is NULL

*How to prove a key*

```sql
-- file: Lab 1.1 · key_counts
SELECT count(*)                          AS rows,
       count(DISTINCT (courier_id))      AS keys,
       count(*) FILTER (WHERE courier_id IS NULL)
                                         AS null_keys
FROM couriers;
```

**102 · 96** rows and distinct courier ids

- **Not a key.** Six ids appear twice. The table is not "one row per courier".

#### [day1#couriers-are-stints] Two rows for one courier

*What the duplicate rows show*

| courier_id | hub_id | valid_from | valid_to |
| --- | --- | --- | --- |
| C004 | H01 | 2024-06-03 | 2026-09-14 |
| C004 | H04 | 2026-09-15 | NULL |

- Grain: **one row per courier per stint at a hub**; key: `(courier_id, valid_from)`
- A courier who moves hub gets a second row: six couriers moved on 15 September, so 96 couriers make 102 rows

#### [day1#one-to-many] Most links between tables are one to many

*How tables connect*

Combining the rows of two tables that match on some columns, most often a foreign key and the key it points at, is a join.

**hubs** 1 → **routes** 6 per hub → **shipments** many per route → **attempts** 1 to 3 per tried shipment

> **Read it as a promise.** How many rows one row can match on the other side is the link's cardinality. Joining down an arrow keeps the count of the lower table, and repeats any total from the upper one.

#### [day1#orphans] An orphan is a value that points at nothing

*The other side of a foreign key*

```sql
-- file: Lab 1.1 · orphans
SELECT count(*)
FROM shipments s
WHERE NOT EXISTS (
  SELECT 1 FROM customers c
  WHERE c.customer_id = s.customer_id);
```

- An orphan drops out of a join **silently**
- Check every foreign key once: five links, five counts
- All five links find their parent here: write that down, it is evidence

#### [day1#minimal-view] Expose only what the analysis needs, and label every table

*Responsible use, from the first table*

- **customers** holds names, phone numbers and addresses, which identify a person: personal data under the Personal Data Protection Law (PDPL)
- The PDPL limits personal data to the minimum the purpose needs
- A district analysis needs `customer_id`, `city`, `district_ar` and nothing else

- **Classification label.** The Data Classification Policy of the National Data Management Office (NDMO) has four levels: Top Secret, Secret, Restricted, Public. Label each table with one.

#### [day1#checkpoint-1] Which grain fits the couriers table?

*Checkpoint*

**Question:** couriers has 102 rows, 96 distinct `courier_id` values, no NULL ids, and columns `valid_from` and `valid_to`. What does one row mean?

- A. One row per courier
- B. One row per courier per stint at a hub
- C. One row per courier, plus six duplicates to drop
- D. One row per hub and its couriers

#### [day1#lab-1-1] The grain sheet

Lab 1.1 · 25 min

Write the grain and the key of each of the six courier tables, prove each key by counting, find the table whose grain is not what its name says, and check five foreign keys for orphans.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_1_grain_sheet.ipynb)

- [ ] Look at the six tables (4 min)
- [ ] Write the grain and the key of each table (6 min)
- [ ] Confirm each key by counting (8 min)
- [ ] Check the foreign keys for orphans (7 min)
- [ ] ✱ Stretch: A minimal customer view for analysts, labelled with its classification

### Session 2: Filters and NULL

#### [day1#s2] Filters and NULL

*Session 2*

- Predict the result of a filter on a column with NULLs
- Explain three-valued logic, NOT IN over a NULL and = NULL
- Rewrite a filter with IS NULL, IS DISTINCT FROM, COALESCE or NOT EXISTS

Course map: Day 1 of 4, session 2 of 4

#### [day1#where-keeps-true] WHERE keeps the rows for which the condition is TRUE, and only those

*What a filter does*

```sql
-- file: sql
SELECT shipment_id, fee_sar
FROM shipments
WHERE service = 'express'
  AND fee_sar > 30
ORDER BY fee_sar DESC
LIMIT 5;
```

- AND, OR, NOT combine conditions; brackets make the order explicit
- Today: the rows WHERE throws away without telling you

#### [day1#three-valued-logic] What does a comparison with NULL return?

*Comparing with a missing value*

| Expression | Result |
| --- | --- |
| `'refused' <> 'refused'` | FALSE |
| `'damaged' <> 'refused'` | TRUE |
| `NULL <> 'refused'` | UNKNOWN: the row is dropped |
| `NULL = NULL` | UNKNOWN |
| `NULL IS NULL` | TRUE |

Neither true nor false: a third value. Logic with TRUE, FALSE and UNKNOWN is three-valued logic; WHERE keeps TRUE only.

#### [day1#not-refused-trap] How many of 20,185 attempts were "not refused"?

*A filter that loses rows*

| Item | Value |
| --- | --- |
| failure_reason <> 'refused' | 3,543 |
| IS DISTINCT FROM 'refused' | 19,773 |

- **Where 16,230 rows went.** A delivered attempt has no failure reason. Its NULL makes the comparison UNKNOWN, so every delivered attempt disappears.

#### [day1#not-in-null] One empty line in a list makes NOT IN return nothing

*The most expensive NULL*

```sql
-- file: Lab 1.2 · F9 and its fix
-- billing's block list: four ids and one NULL
SELECT count(*) FROM shipments
WHERE customer_id NOT IN (SELECT customer_id FROM blocked);
-- 0

SELECT count(*) FROM shipments s
WHERE NOT EXISTS (SELECT 1 FROM blocked b
                  WHERE b.customer_id = s.customer_id);
-- 16,970
```

- `x NOT IN (a, b, NULL)` means `x <> a AND x <> b AND x <> NULL`
- The last part is UNKNOWN, so no row is ever TRUE
- **NOT EXISTS** asks a different question and has no such trap

#### [day1#two-spellings-of-none] Prepaid shipments say "no cash" in two ways

*What an average counts*

- **10,052** prepaid with NULL
- **199** prepaid with 0.00
- **460.53 · 474.13** avg over every row · over COD shipments

Aggregates skip NULL but count zero: the 199 zeros pull the average below the true cash collected per COD shipment.

#### [day1#null-toolkit] Five tools that make NULL explicit

*Say what you mean*

| Tool | Use it for |
| --- | --- |
| `IS NULL`, `IS NOT NULL` | testing for a missing value; never `= NULL` |
| `IS DISTINCT FROM` | "different, counting NULL as a value" |
| `coalesce(x, default)` | a stated replacement for a missing value |
| `NOT EXISTS` | "has no match", in place of NOT IN |
| `count(*)` vs `count(x)` | all rows vs rows where x is known |

#### [day1#checkpoint-2] How many attempts are "not damaged"?

*Checkpoint*

**Question:** 20,185 attempts; 3,955 failed, 326 of them as damaged; delivered attempts have a NULL reason. What does `WHERE failure_reason <> 'damaged'` count?

- A. 19,859
- B. 3,303
- C. An error: the column has NULLs
- D. 3,629

#### [day1#lab-1-2] Ten filters where NULL decides

Lab 1.2 · 25 min

Predict, then run, ten filters on attempts and shipments where NULL changes the answer, score the predictions, and rewrite three filters so they answer the team's question.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_2_null_filters.ipynb)

- [ ] Read the facts and the NULL profile (4 min)
- [ ] Predict the row count of ten filters (8 min)
- [ ] Run them and score your predictions (5 min)
- [ ] Rewrite three filters so they answer the question (8 min)
- [ ] ✱ Stretch: count(\*), count(col) and count(DISTINCT col) on one column

### Session 3: Joins that do not double count

#### [day1#s3] Joins that do not double count

*Session 3*

- Predict the row count of a join before running it
- Recognise a fan-out in an inflated total
- Use semi and anti joins for existence questions

Course map: Day 1 of 4, session 3 of 4

#### [day1#join-matches-rows] A join returns one row for every pair of rows that match

*What a join returns*

| shipment | attempt | outcome |
| --- | --- | --- |
| MX2609030008 | 1 | failed |
| MX2609030008 | 2 | failed |
| MX2609030008 | 3 | delivered |
| MX2609030009 | 1 | delivered |

- Two shipments, four attempts: the join returns **four** rows
- Every column of the shipment is repeated on each of its attempts, **fee included**
- The result has the grain of the many side

#### [day1#join-kinds] Each kind of join answers a different question

*Four joins you will use*

- **Inner join.** Pairs that match. Unmatched rows on either side disappear.
- **Left join.** Every left row; NULLs where nothing matched. Still repeats on many matches.
- **Semi join.** Left rows with at least one match, each once. `EXISTS`.
- **Anti join.** Left rows with no match. `NOT EXISTS`.

DuckDB also writes the last two as `SEMI JOIN` and `ANTI JOIN`; other engines use `EXISTS`, which works everywhere.

#### [day1#predict-row-count] Predict the row count of a join from the grain

*Before you run it*

| Join | Cardinality | Rows |
| --- | --- | --- |
| shipments to hubs | many to one | 16,987 |
| shipments to attempts | one to many | 20,185 |
| shipments LEFT JOIN attempts | one to many, keep all | 20,653 |
| attempts to couriers on courier_id | many to many, by the stints | 21,519 |
| shipments SEMI JOIN attempts | existence | 16,519 |

#### [day1#lead-revenue] September's revenue, with and without the join to attempts

*A revenue total after a join*

- **204,121** The lead's total, joined to attempts
- **168,136** the shipments alone
- **21%** inflation; most riyals at City C5 South

The join added 35,985 riyals: every shipment with a second or third attempt paid its fee again. A join that repeats rows like this is a fan-out.

#### [day1#aggregate-before-join] Keep one row per shipment: drop the join, use EXISTS, or aggregate first

*The fix*

```sql
-- file: Lab 1.3 · revenue_fixed
SELECT s.dest_hub, sum(s.fee_sar) AS revenue
FROM shipments s
WHERE s.status = 'delivered'
  AND s.created_at >= DATE '2026-09-01'
  AND s.created_at <  DATE '2026-10-01'
  AND EXISTS (SELECT 1 FROM delivery_attempts a
              WHERE a.shipment_id = s.shipment_id)
GROUP BY s.dest_hub;
```

- **EXISTS**: the condition reads the attempts without multiplying shipments
- **Aggregate first**: reduce the attempts to one row per shipment, then join
- **Reconcile**: the fixed total must equal the sum over shipments alone

#### [day1#anti-join-untried] An anti join finds the 468 shipments no courier tried

*Questions about what is missing*

```sql
-- file: Lab 1.3 · untried
SELECT s.status, count(*) AS shipments
FROM shipments s
ANTI JOIN delivery_attempts a USING (shipment_id)
GROUP BY ALL;
```

| status | shipments |
| --- | --- |
| cancelled | 236 |
| in_transit | 232 |

Check: 468 is exactly what the left join added. Two ways to the same number is a test.

#### [day1#checkpoint-3] How many rows will this join return?

*Checkpoint*

**Question:** A hub has 6 routes and 14 courier stints. You join that hub to its routes and to its couriers, both on `hub_id`. How many rows for this hub?

- A. 84
- B. 20
- C. 14
- D. 1

#### [day1#lab-1-3] The revenue that counted twice

Lab 1.3 · 25 min

Find and fix a September revenue total inflated by a one-to-many join to delivery attempts, predict the row count of ten joins, and list the shipments no courier tried with an anti join.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_3_fan_out.ipynb)

- [ ] Run the hub performance lead's query and compare it with the shipments alone (4 min)
- [ ] Predict the row count of ten joins, then run them (8 min)
- [ ] Fix the revenue query (7 min)
- [ ] Shipments that no courier tried: an anti join (6 min)
- [ ] ✱ Stretch: Join attempts to the courier stint valid on the attempt's day

### Session 4: Grouping and common table expressions

#### [day1#s4] Grouping and common table expressions

*Session 4*

- Group rows and filter groups with HAVING
- Count subsets inside a group with FILTER
- Build a query from named steps whose grain you check

Course map: Day 1 of 4, session 4 of 4

#### [day1#group-by-changes-grain] Which grain comes out of a GROUP BY?

*Grouping*

```sql
-- file: sql
SELECT dest_hub,
       count(*)      AS shipments,
       sum(fee_sar)  AS fees,
       avg(weight_kg) AS avg_kg
FROM shipments
GROUP BY dest_hub;
```

- Input grain: one row per shipment. Output grain: **one row per hub**
- Every column in SELECT is either grouped or aggregated
- `avg` skips the 260 shipments with no weight: say so in the report

#### [day1#filter-inside-group] FILTER counts a subset inside each group without a second query

*Counting a part of each group*

```sql
-- file: Lab 1.4 · q1
-- a named first step: shipments not cancelled
WITH live AS (SELECT * FROM shipments WHERE status <> 'cancelled')
SELECT dest_hub,
       round(100.0 * count(*) FILTER (WHERE status = 'delivered')
             / count(*), 1) AS delivered_pct
FROM live
GROUP BY dest_hub;
```

Standard SQL writes the same as `sum(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END)`; both work in DuckDB.

#### [day1#where-vs-having] WHERE filters rows before grouping; HAVING filters groups after

*Two filters, two moments*

1. **1 · FROM** the rows
2. **2 · WHERE** keep rows
3. **3 · GROUP BY** one row per group
4. **4 · HAVING** keep groups
5. **5 · SELECT** the columns

> **Example.** "Failed attempts only" is a WHERE; "hubs where over 25% of failures are address not found" is a HAVING.

#### [day1#ctes-in-steps] Build a query from named steps, and count each step

*Named steps*

```sql
-- file: Lab 1.4 · q2
WITH per_shipment AS (     -- one row per tried shipment
  SELECT shipment_id, count(*) AS attempts,
         bool_or(outcome = 'delivered') AS delivered
  FROM delivery_attempts GROUP BY shipment_id)
SELECT s.dest_hub,
       round(100.0 * count(*) FILTER
         (WHERE attempts = 1 AND delivered)
         / count(*), 1) AS first_attempt_pct
FROM per_shipment JOIN shipments s USING (shipment_id)
GROUP BY s.dest_hub;
```

- A step named in WITH is a common table expression (CTE)
- This CTE reduces attempts to **one row per shipment** first
- So the join back to shipments is one to one: no fan-out
- Run `SELECT count(*) FROM per_shipment` on its own: 16,519

#### [day1#hub-answers] City C1 delivers on the first knock three times in four; City C5 North nearly nine in ten

*Success on the first knock*

| Item | Value |
| --- | --- |
| City C5 North (H01) | 88.3% |
| City C5 South (H02) | 83.5% |
| City C3 South (H04) | 80.6% |
| City C6 (H08) | 76.9% |
| City C1 (H07) | 74.2% |

First-attempt success per hub, five of eight hubs. City C1 also takes longest: 2.18 days from creation to delivery on average.

#### [day1#checkpoint-4] Where does the condition go?

*Checkpoint*

**Question:** You want the hubs that had more than 600 failed attempts. Which query is right?

- A. WHERE outcome = 'failed' AND count(\*) > 600, then GROUP BY
- B. GROUP BY, then HAVING count(\*) > 600
- C. WHERE outcome = 'failed', GROUP BY, then HAVING count(\*) > 600
- D. GROUP BY, then HAVING outcome = 'failed' AND count(\*) > 600

#### [day1#lab-1-4] Five hub questions, built in steps

Lab 1.4 · 25 min

Answer five hub-performance questions (delivered rate, first-attempt success, days to deliver, cash collected, address failures) with grouped queries built from common table expressions, checked against reference results.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_4_hub_ctes.ipynb)

- [ ] Delivered rate per hub (5 min)
- [ ] First-attempt success per hub (5 min)
- [ ] Days from creation to delivery per hub (5 min)
- [ ] Cash collected per hub in October (5 min)
- [ ] Hubs where address not found is over a quarter of failures (5 min)
- [ ] ✱ Stretch: All five answers in one table, one row per hub

#### [day1#wrap-up] Three things to keep

*Day 1 · wrap-up*

- **Grain first.** Write what one row means, then prove the key by counting. couriers was stints, not couriers.
- **NULL is unknown.** WHERE drops UNKNOWN rows silently. NOT IN over one NULL returns nothing; NOT EXISTS does not.
- **Joins multiply.** Predict the row count. Aggregate, or use EXISTS, before a total meets a many side.

#### [day1#next] Windows and checks

*Tomorrow · Day 2*

Rank routes without losing rows, compare each week with the last, put attempts in order, and test ten queries an assistant wrote. Day 2 labs need none of today's files.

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

## Day 3: Wrangle with dataframes

#### [day3#title] Wrangle with dataframes

*SDAIA Academy · SQL and Data Wrangling*

Day 3

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FN-104

#### [day3#review-day-2] A top three that changes between runs

*Review of Day 2*

**Question:** The hub performance lead's "three slowest routes per hub" shows a different third route for City C3 North on two runs of the same query over the same data. What is the most likely cause?

- A. A shipment was added between the runs
- B. A tie ranked with row_number and no tie-breaker
- C. A ROWS frame that skips a missing day
- D. A NULL in the hours column

#### [day3#agenda] Wrangle with dataframes

*Today*

- **Session 1 · Loading and typing**: Say what each column is before the library guesses: ids as text, nullable numbers, dates read day first
- **Session 2 · Missing values and duplicates**: Remove duplicates by a key and a rule, treat each missing field on purpose, and log every row
- **Session 3 · Reshape and join**: Tidy data has one row per observation; melt, pivot and validated joins get it there
- **Session 4 · Same result, two engines**: The same cleaning step in SQL and in a dataframe, compared row by row, shows what each engine assumes

### Session 1: Loading and typing

#### [day3#s1] Loading and typing

*Session 1*

- Load a file with explicit, nullable types
- Parse day-first dates and formatted numbers
- Record each type decision with its reason

Course map: Day 3 of 4, session 1 of 4

#### [day3#raw-export] The dispatch export, as it arrives

*Raw exports*

> **Recap.** A CSV (comma-separated values) file holds a table as lines of text: one record per line, fields split by commas.

```plaintext
# file: data/raw/exports/shipments_2026-08.csv
Shipment No,Created,Customer ID,Customer Phone,Hub,Route,Service,Weight (kg),Fee (SAR),COD (SAR),Status,Updated At
MX2608010001,01/08/2026 12:56,K01392,0598234327,H01,H01-R3,standard,0.70,19.05,,Delivered ,2026-08-02 20:52:31
MX2608010111,01/08/2026 13:51,K01436,0545842594,H06,H06-R3,standard,67.10,"1,548.07",,DELIVERED,2026-08-03 11:06:54
MX2608020103,02/08/2026 08:32,K02824,0587391193,H06,H06-R1,standard,n/a,31.98,,delivered,2026-08-03 17:46:15
```

- Three monthly files, 17,615 data rows, for 16,987 shipments
- pandas loads it as a dataframe: a table in memory, with one type per column
- A CSV file has no types: only fields, separators and quotes. Every column is a guess until you say otherwise

#### [day3#defaults-guess] Read with no options, four columns came out wrong

*What the defaults guessed*

| Column | Default type | What went wrong |
| --- | --- | --- |
| Customer Phone | whole number | 0598234327 became 598234327 |
| Created | text | a date left as text |
| Weight (kg) | decimal number | `n/a` and empty became missing, with no message; `-1` stayed as a weight |
| Fee (SAR) | text | large fees carry a thousands separator: "1,548.07" |

Nothing failed. Every problem is silent.

#### [day3#day-first] What does pandas make of 03/08/2026, the third of August?

*Dates*

```python
# file: python
pd.to_datetime("03/08/2026")
```

```python
# file: result
# Timestamp('2026-03-08 00:00:00'): 8 March
```

```python
# file: python, with a format
pd.to_datetime("03/08/2026", format="%d/%m/%Y")
# Timestamp('2026-08-03 00:00:00')
```

- Days 1 to 12 parse either way, so the error passes most checks
- Day 13 and later cannot be a month: a column read month first stops there with an error
- **Always give a format.** A format never guesses

#### [day3#text-first] Read everything as text, then convert each column on purpose

*The method*

```python
# file: Lab 3.1 · load_month
raw = pd.read_csv(path, dtype=str, keep_default_na=False)
typed = pd.DataFrame({
    "shipment_id": raw["Shipment No"].astype("string"),
    "created_at":  pd.to_datetime(raw["Created"], format="%d/%m/%Y %H:%M"),
    "phone":       raw["Customer Phone"].astype("string"),
    "weight_kg":   pd.to_numeric(raw["Weight (kg)"].replace(
                       {"": None, "n/a": None, "-1": None})).astype("Float64"),
    "fee_sar":     pd.to_numeric(raw["Fee (SAR)"].str.replace(",", "")).astype("Float64"),
})
```

Each line is a decision you can log, test and repeat next month.

#### [day3#nullable-types] Nullable types keep "missing" as missing, without changing the type

*Types that allow a gap*

| Type | Holds | Missing is |
| --- | --- | --- |
| `string` | identifiers, codes, phone numbers | `<NA>` |
| `Float64`, `Int64` | quantities: weights, fees, counts | `<NA>`, and the column stays numeric |
| `boolean` | flags | `<NA>`, not False |
| `datetime64` | moments | `NaT` |

The capitalised types are pandas' nullable ones. An integer column with one gap stays integer as `Int64`.

#### [day3#type-log] The type log says what each column was, what it became, and why

*The record of decisions*

| column | raw | type | reason |
| --- | --- | --- | --- |
| phone | 0598234327 | string | an identifier; a number drops the 0 |
| created_at | 01/08/2026 12:56 | datetime, %d/%m/%Y | day first |
| weight_kg | n/a, -1, empty | Float64, missing | three spellings of unknown |
| cod_sar | empty | Float64, missing | no cash on delivery, not 0 |

#### [day3#checkpoint-1] Which type for the customer's phone?

*Checkpoint*

**Question:** The export's Customer Phone column holds ten digits, always starting with 05. You will match it against the customer relationship management system (CRM) on Day 4. Which type do you load it as?

- A. A 64-bit integer, to save memory
- B. A float, to allow missing values
- C. A category
- D. Text (string)

#### [day3#lab-3-1] Typed from the start

Lab 3.1 · 25 min

Load the three monthly dispatch exports with explicit types, see what the defaults got wrong (phones, dates, fees), parse dates and numbers, and record each type decision in a type log.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_1_typed_loading.ipynb)

- [ ] Read one export with the defaults and list what went wrong (5 min)
- [ ] Declare the types of every column (7 min)
- [ ] Parse the dates and the numbers (8 min)
- [ ] Write the type log (5 min)
- [ ] ✱ Stretch: The same load in Polars with a declared schema

### Session 2: Missing values and duplicates

#### [day3#s2] Missing values and duplicates

*Session 2*

- Tell exact duplicates from key duplicates
- Keep the latest row per key with a stated rule
- Write a cleaning log that accounts for every dropped or changed row

Course map: Day 3 of 4, session 2 of 4

#### [day3#two-kinds-of-duplicate] Exact duplicates are one record twice; key duplicates are two records about one thing

*Duplicates*

- **Exact: 382 rows.** Each monthly export also holds the first day of the next month. The same row is in two files. Drop the copy.
- **By key: 246 rows.** The same shipment with another status, and an update time that is earlier or the same. Not a copy: history. Keep one row by a rule.

17,615 rows in, 16,987 shipments out: every one of the 628 dropped rows is one of these two kinds.

#### [day3#keep-latest] One spelling per status, then the latest row per shipment

*The rule for key duplicates*

```python
# file: Lab 3.2 · latest
df["status"] = (df.status_raw.str.strip()
                .str.lower()
                .str.replace(" ", "_"))
latest = (df.sort_values(["shipment_id", "updated_at"])
            .drop_duplicates("shipment_id", keep="last"))
```

- "Delivered ", "DELIVERED" and "delivered" must count as one status: bringing them to one spelling is normalising
- The grain after this step: **one row per shipment**, its latest state
- Check it: 16,987 rows, the same as the operations database

#### [day3#tie-keeps-wrong] "Keep the last" got 14 statuses wrong where two rows tie on update time

*When two updates tie*

| updated_at | status |
| --- | --- |
| same moment | delivered |
| same moment | in_transit, written after it |

- **Order is not a rule.** With equal times, "last" means last in the file. A stated rule (a final status beats in transit) gives 0 disagreements with the database.

#### [day3#missing-treatments] Each missing field gets its own treatment, chosen and counted

*Missing values*

| Field | Missing | Treatment | Rows |
| --- | --- | --- | --- |
| hub_id | empty | **derive**: the route id starts with the hub | 279 |
| weight_kg | empty, n/a, -1 | **keep missing** and flag it | 353 |
| cod_sar | written as 0 | **recode**: 0 means "no cash", as empty does | 199 |

> **What goes wrong.** One rule for everything (drop every row with a gap, or fill every gap with 0) loses real shipments or invents weights.

#### [day3#cleaning-log] The cleaning log adds up: rows in equal rows out plus rows dropped

*Accounting for every row*

| rule | before | after | changed |
| --- | --- | --- | --- |
| drop exact copies from overlapping exports | 17,615 | 17,233 | 0 |
| keep the latest update per shipment | 17,233 | 16,987 | 0 |
| hub derived from route | 16,987 | 16,987 | 279 |
| COD 0 made missing | 16,987 | 16,987 | 199 |

17,615 = 16,987 + 628. A rule that drops rows without a line here is a hidden decision.

#### [day3#checkpoint-2] Which treatment for the missing hubs?

*Checkpoint*

**Question:** 279 export rows have an empty Hub. Every row has a route id such as H04-R1, and route ids start with their hub. What do you do?

- A. Derive the hub from the route, and log 279 values changed
- B. Drop the 279 rows, and log 279 dropped
- C. Fill with the most frequent hub, City C5 North
- D. Leave them empty; analysts can skip them

#### [day3#lab-3-2] Duplicates, gaps and the cleaning log

Lab 3.2 · 25 min

Resolve duplicate shipments (overlapping exports and status history), choose a treatment for each missing field, and write a cleaning log in which rows in equal rows out plus rows dropped.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_2_duplicates_missing.ipynb)

- [ ] Exact duplicates from overlapping exports (5 min)
- [ ] Key duplicates: keep the latest update (7 min)
- [ ] A treatment for each missing field (6 min)
- [ ] The cleaning log adds up (7 min)
- [ ] ✱ Stretch: Rows that tie on update time: a rule that breaks the tie

### Session 3: Reshape and join

#### [day3#s3] Reshape and join

*Session 3*

- Melt a wide sheet into long form
- Pivot long data into one row per entity and period
- Join with validated cardinality and an indicator

Course map: Day 3 of 4, session 3 of 4

#### [day3#tidy-data] One variable per column, one observation per row, one kind of unit per table

*The shape of a table*

| Hub | 2026-08 volume | 2026-08 on-time % | ... |
| --- | --- | --- | --- |
| City C5 North | 1119 | 93.8 | ... |
| City C5-South | 912 | 91.8 | ... |

- The lead's sheet has **nine value columns**: three months times three indicators
- Each column name holds two variables: the **month** and the **indicator**
- Easy to read by eye; hard to join, filter or chart
- A table that keeps the three rules is tidy data; this sheet breaks the first

#### [day3#melt-then-split] Melt the value columns into rows, then split the column name

*Wide to long*

```python
# file: Lab 3.3 · to_long
long = wide.melt(id_vars="Hub", var_name="column", value_name="value")
long[["month", "indicator"]] = long["column"].str.split(" ", n=1, expand=True)
```

| hub_name | month | indicator | value |
| --- | --- | --- | --- |
| City C5 North | 2026-08 | volume | 1119 |
| City C5-South | 2026-08 | volume | 912 |

8 hubs, 3 months, 3 indicators: 72 rows, one per observation.

#### [day3#names-do-not-match] Two of eight hub names in the sheet do not match the system

*Before any join*

| Sheet | System |
| --- | --- |
| City C5-South | City C5 South |
| City C3 South | City C3 South |

- A join on the name silently loses both hubs
- Build a **key**: lower case, hyphens as spaces, one space between words
- Then map names to `hub_id` and join on the id

#### [day3#pivot-back] Pivot to one row per hub and month, one column per indicator

*Long to the shape you need*

```python
# file: Lab 3.3 · to_hub_month
sheet = long.pivot(index=["hub_id", "month"],
                   columns="indicator", values="value").reset_index()
```

- **24 rows.** 8 hubs times 3 months. The grain matches the system's monthly volumes, so the two can be joined one to one.
- **pivot refuses duplicates.** If two rows share a hub, a month and an indicator, pivot raises an error. That error is a check.

#### [day3#validated-join] validate and indicator turn a silent join into a checked one

*A join that checks itself*

```python
# file: Lab 3.3 · checked_join
j = sheet.merge(system, on=["hub_id", "month"], how="outer",
                validate="one_to_one", indicator=True)
assert (j["_merge"] == "both").all()
assert len(j) == len(sheet) == len(system)
```

- To see rows lost on either side, keep every row of both, matched or not: `how="outer"`, an outer join
- `validate` raises if a key repeats on a side that should be unique: fan-out caught
- `indicator` marks rows found on one side only: lost rows caught
- The row-count assertion states the grain you expect

#### [day3#city-c2-september] Hub volumes from the sheet and from the system, month by month

*The sheet against the system*

- **755** the sheet, City C2, September
- **655** the system
- **23 / 24** hub-months that agree exactly

City C2's September is 100 too many: a hand-typed number. The checked join found it because every other row matched exactly.

#### [day3#checkpoint-3] What should this join do?

*Checkpoint*

**Question:** You join the 24-row sheet to the 24-row system table on hub and month. One hub name failed to map, so its three sheet rows have no hub_id. An inner join returns 21 rows. What should your check have done?

- A. Nothing: 21 rows is a valid result
- B. Switch to a left join and continue
- C. Fail: an outer join with an indicator shows three rows on each side unmatched
- D. Rely on validate="one_to_one" to raise

#### [day3#lab-3-3] From a wide sheet to a checked join

Lab 3.3 · 25 min

Melt the hand-kept wide hub-indicator sheet to long form, map its hub names to ids, pivot it to one row per hub and month, and join it with system volumes with validated cardinality and row-count checks.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_3_reshape_join.ipynb)

- [ ] Melt the wide sheet to long form (6 min)
- [ ] Map the sheet's hub names to hub ids (6 min)
- [ ] Pivot to one row per hub and month (5 min)
- [ ] Join with the system volumes and check the counts (8 min)
- [ ] ✱ Stretch: The same reshape in Polars with unpivot and pivot

### Session 4: Same result, two engines

#### [day3#s4] Same result, two engines

*Session 4*

- Translate one cleaning step between SQL and a dataframe
- Compare two results row by row with an outer join
- Explain eager and lazy evaluation

Course map: Day 3 of 4, session 4 of 4

#### [day3#one-step-two-engines] The same step in SQL and in pandas: two descriptions of one rule

*Two engines*

```sql
-- file: DuckDB
SELECT * FROM s
QUALIFY row_number() OVER (
  PARTITION BY shipment_id
  ORDER BY updated_at DESC) = 1
```

```python
# file: pandas
s.sort_values("updated_at")
 .drop_duplicates("shipment_id",
                  keep="last")
```

Both keep the latest row per shipment. Then both count delivered shipments per hub and month. They should agree.

#### [day3#engines-disagree] SQL counted 16,230 delivered, pandas 15,960

*Two counts of one thing*

| hub_id | month | SQL | pandas | cause |
| --- | --- | --- | --- | --- |
| NULL | 2026-08 to 10 | 87, 89, 90 | no row | pandas groupby drops a missing key |
| H01 | 2026-09 | 1,027 | 1,026 | a tie on updated_at |
| H06 | 2026-10 | 465 | 464 | a tie on updated_at |

Seven rows differ. Three are the missing hub; four are ties, broken differently by each engine.

#### [day3#null-group] SQL groups NULL keys together; pandas drops them unless told otherwise

*Cause 1*

- GROUP BY puts every NULL key in **one group**
- `df.groupby(...)` leaves rows with a missing key **out** by default
- `groupby(..., dropna=False)` keeps them

- **The decision.** Derive the hub from the route first (Lab 3.2's rule), so no key is missing in either engine.

#### [day3#tie-rule-both] A tie with no rule is broken by whatever order the engine meets it in

*Cause 2*

```sql
-- file: Lab 3.4 · step_sql_fixed
QUALIFY row_number() OVER (
  PARTITION BY shipment_id
  ORDER BY updated_at DESC,
           CASE status WHEN 'delivered' THEN 3 WHEN 'returned' THEN 2
                       WHEN 'cancelled' THEN 1 ELSE 0 END DESC) = 1
```

The pandas version sorts by the same rank. After the two decisions, the engines agree on every row: 16,230 delivered, as in the clean table and the database.

#### [day3#eager-and-lazy] An eager engine runs each line; a lazy one plans the whole step first

*When the work happens*

- **Eager: pandas.** Every method call runs at once and returns a full dataframe. Easy to inspect, step by step.
- **Lazy: Polars scan, DuckDB.** The steps build a plan. At `collect()` the optimiser reads only the needed columns and filters early.

Here the lazy plan reads 6 of the file's 13 columns. On this laptop, average of five runs each: DuckDB 44 ms, pandas 86 ms, Polars lazy 13 ms.

#### [day3#checkpoint-4] Why do the two counts differ?

*Checkpoint*

**Question:** Counting delivered shipments per hub and month over three months, SQL's `GROUP BY hub_id, month` returns 27 rows; pandas' `groupby(["hub_id", "month"])` on the same data returns 24. Every other step is the same. What is the most likely cause?

- A. pandas rounds the counts differently
- B. Some rows have no hub_id: SQL keeps them as a group, pandas drops them
- C. SQL makes two groups for each of three hubs
- D. pandas lost rows in a join

#### [day3#lab-3-4] One step, two engines

Lab 3.4 · 25 min

Write one cleaning step (normalise status, keep the latest row, count delivered per hub and month) in SQL and in pandas, compare the outputs row by row, explain each difference, and read the plan of a lazy version.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_4_two_engines.ipynb)

- [ ] The step in SQL (6 min)
- [ ] The same step in pandas (6 min)
- [ ] Compare the two row by row (6 min)
- [ ] Fix both so they agree (4 min)
- [ ] The step as a lazy plan (3 min)
- [ ] ✱ Stretch: Time the three versions on the full exports

#### [day3#wrap-up] Three things to keep

*Day 3 · wrap-up*

- **Type on purpose.** Read as text, convert each column with a format, keep missing as missing, and log each decision.
- **Account for every row.** Exact copies and key duplicates need different rules. In equals out plus dropped, per rule.
- **Check every join and every engine.** validate and indicator catch fan-out and lost rows; a row-by-row comparison catches different defaults.

#### [day3#next] Formats, text and validation

*Tomorrow · Day 4*

The boundary of the system: three file formats measured, Arabic names that must match across billing and the CRM, Hijri dates, times from three clocks, and checks that stop a bad daily batch. The capstone brief comes at the end of the day.

## Day 4: Formats, text and validation

#### [day4#title] Formats, text and validation

*SDAIA Academy · SQL and Data Wrangling*

Day 4

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FN-104

#### [day4#review-day-3] The cleaning log that does not add up

*Review of Day 3*

**Question:** A cleaning log reads: 17,615 rows in, 382 exact copies dropped, 246 key duplicates dropped, 16,990 rows out. What do you do before anyone uses the table?

- A. Accept it: three rows in seventeen thousand is noise
- B. Run the duplicate rule a second time
- C. Find the three rows the log does not account for
- D. Change the log to 16,987 rows out

#### [day4#agenda] Formats, text and validation

*Today*

- **Session 1 · Choosing a file format**: Delimited, JSON Lines and columnar files differ in size, speed, the types they keep and who can read them
- **Session 2 · Arabic names as matching keys**: Correct text still fails an equality test: find the character that differs, build normalised keys beside the written values, and join on name and phone, accepting exactly one candidate
- **Session 3 · Dates and time zones**: Convert every date and time to one standard: Gregorian dates and times with their offset
- **Session 4 · Checks that stop a bad batch**: Declare what a good batch looks like, then reject the batch or quarantine rows, always with a reason

### Session 1: Choosing a file format

#### [day4#s1] Choosing a file format

*Session 1*

- Write one table in three formats
- Measure size, read time and types kept
- Recommend a format for a given use

Course map: Day 4 of 4, session 1 of 4

#### [day4#three-uses] One table, three destinations: a partner, an archive, a feed

*The integration engineer's question*

- **A partner.** Tools unknown. Must open the file without asking which library it needs.
- **The monthly archive.** Read many times, by analysts, for months. Size and speed matter; types must survive.
- **An event feed.** Records arrive one at a time and are appended. Each must be complete on its own.

The table is Day 3's 16,987 clean shipments. Today's lab writes it three ways and measures.

#### [day4#three-formats] Text by rows, records by lines, or typed columns

*What each format stores*

> **Recap.** JSON Lines is a text file with one JSON (JavaScript Object Notation) record per line, as event logs are written.

| Format | Layout | Types stored | Defined by |
| --- | --- | --- | --- |
| CSV | rows of text fields | none | RFC 4180 |
| JSON Lines | one JSON object per line | string, number, true/false, null | jsonlines.org |
| Parquet | columnar: each column's values stored together; compressed | every column's type, in the file | Apache Parquet |

JSON has no date type: a timestamp travels as text, and the reader must guess or be told.

#### [day4#format-measures] The same table in three formats, measured

*Size, speed and types*

| Format | Size | Read, best of 7 | Types kept |
| --- | --- | --- | --- |
| CSV | 2,017.6 KB | 7.6 ms | 3 of 5 |
| JSON Lines | 4,995.1 KB | 101.8 ms | 4 of 5 |
| Parquet | 600.6 KB | 12.3 ms | 5 of 5 |

Parquet is a third the size of CSV and keeps all five types. CSV lost the phone's leading 0 and the timestamp type. JSON Lines lost the phone. In this run CSV read fastest: the table is small. On another machine Parquet may win.

#### [day4#codecs] One Parquet file, written four ways

*Compression*

The method a file is compressed with is its codec.

| Item | Value |
| --- | --- |
| no compression | 926.7 KB |
| snappy (the default) | 600.6 KB |
| gzip | 478.6 KB |
| zstd | 474.7 KB |

Most of the saving is the column layout: even uncompressed, Parquet is less than half the CSV's 2,017.6 KB.

#### [day4#columns-read] A query that needs two columns reads two: 7% of the Parquet file

*Reading part of a file*

| Question: fees by hub | Bytes read |
| --- | --- |
| Parquet, columns `hub_id` and `fee_sar` | 42.1 KB |
| Parquet, all 13 columns | 594.0 KB |
| CSV, any question | 2,017.6 KB, every byte parsed |

Most analysis questions touch a few columns. A columnar file lets the reader skip the rest.

#### [day4#recommend] Choose by the reader, not by habit

*The recommendation*

| Use | Format | Because |
| --- | --- | --- |
| a partner whose tools are unknown | CSV + a data dictionary | every tool reads it; the dictionary lists each column's type and meaning |
| the monthly archive and analysis | Parquet | smallest, fast, and the types travel in the file |
| an event feed or API log | JSON Lines | each line is a complete record; appendable |

> **What goes wrong.** A CSV sent without a dictionary: the partner reads phones as numbers, and the leading 0 is gone before anyone notices.

#### [day4#checkpoint-1] Which format for the archive?

*Checkpoint*

**Question:** Analysts will read each month's shipments many times, usually a few columns at a time, and need the timestamps as timestamps. Which format do you archive in?

- A. Parquet
- B. CSV
- C. JSON Lines
- D. An Excel workbook

#### [day4#lab-4-1] Three formats, measured

Lab 4.1 · 25 min

Write the clean shipment table as CSV, JSON Lines and Parquet, measure size on disk and read time, check which types survive a round trip, and recommend a format for each use.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_1_file_formats.ipynb)

- [ ] Write the table three ways (5 min)
- [ ] Size on disk (4 min)
- [ ] Read time, best of several runs (6 min)
- [ ] Which types survive the round trip (6 min)
- [ ] A recommended format for each use (4 min)
- [ ] ✱ Stretch: Compression codecs of the columnar file

### Session 2: Arabic names as matching keys

#### [day4#s2] Arabic names as matching keys

*Session 2*

- Explain from their characters why two spellings of one name are not equal in SQL or a dataframe
- Normalise Arabic letters, marks, elongation and digits into keys kept beside the written values
- Join on the keys in SQL, accept exactly one candidate per account and check the matches

Course map: Day 4 of 4, session 2 of 4

#### [day4#recall-decoding] The files are already read correctly: the problem today starts after that

*Text that is already correct*

> **Recap.** A file stores text as bytes; its encoding, such as UTF-8 or Windows-1256, says how. Decoding reads them back; the wrong encoding garbles the text.

| File | As it arrives | Read with |
| --- | --- | --- |
| CRM customers | UTF-8 | `encoding="utf-8"` |
| legacy billing export | Windows-1256 | `encoding="cp1256"` |
| partner billing file | UTF-8, decoded twice | `s.encode("cp1256").decode("utf-8")` |

Lab 4.2's first cell does all three. The names are now correct Arabic text, and most still do not match.

#### [day4#exact-text] How many billing accounts does exact text link to the CRM?

*Names as they were written*

- **1,800** billing accounts, legacy and partner
- **630** equal to a CRM name and phone, character for character: 35.0%
- **1,170** fail, though the truth file puts every account's customer in the CRM

SQL's `=` and a pandas merge compare text character by character. One different character makes a different name.

#### [day4#code-points] Two names that look alike differ in one character

*Look at the characters*

|  | Name | First character |
| --- | --- | --- |
| billing, account B700006 | افلان فلان الفلاني | `U+0627` ARABIC LETTER ALEF |
| CRM, the same customer | إفلان فلان الفلاني | `U+0625` ALEF WITH HAMZA BELOW |

Unicode, the standard for the characters of every script, gives each character a number: its code point, written U+ and at least four hexadecimal digits.

```python
# file: python
[f"U+{ord(ch):04X}" for ch in name]
```

> **Method.** Print the code points of a near miss. The first difference names the rule you need.

#### [day4#letter-variants] Arabic names vary in ways a computer sees as different text

*One name, many spellings*

| Variant | Example | Rule |
| --- | --- | --- |
| diacritics (marks) | عَلَّان · علان | remove Unicode category Mn |
| tatweel | فـلان · فلان | remove U+0640 |
| alef forms | إفلان · افلان | أ إ آ ٱ become ا |
| ya and ta marbuta | فلانة · فلانه | ى becomes ي, and ة becomes ه |
| a split compound | عبد الفلان · عبدالفلان | join عبد to the next word |
| digits | ٠٥٥١٢٣٤٥٦٧ · 0551234567 | Arabic-Indic to Western; +966 to 0 |

#### [day4#match-rates] Each rule raises the match rate, and none makes a wrong match

*One rule at a time*

| Item | Value |
| --- | --- |
| no rule | 35.0% |
| + phone | 61.9% |
| + spaces, diacritics | 71.2% |
| + tatweel | 81.8% |
| + alef | 91.8% |
| + ya_ta, abd | 98.9% |

1,800 billing accounts; every match checked against the truth file.

#### [day4#key-not-value] The rules make a matching key, a normalised copy; the name stays as written

*Where the rules go*

```python
# file: Lab 4.2 · match
billing["name_key"]  = billing.customer_name.map(norm_name)
billing["phone_key"] = billing.mobile.map(norm_phone)
crm["name_key"]      = crm.name_ar.map(norm_name)
crm["phone_key"]     = crm.phone.map(norm_phone)
pairs = billing.merge(crm, on=["name_key", "phone_key"])
```

> **What goes wrong.** Writing the key over the name: a letter is lost for good, and the customer's letter arrives addressed as فلانه.

#### [day4#name-not-a-key] A name alone is not a key: 4,000 customers share 65 name keys

*Day 1's keys, again*

- **897,532** rows from a join on the name key alone, for 1,800 accounts
- **1,780** accounts with exactly one candidate on name and phone

> **What goes wrong.** Matching on the name only: each account fans out to hundreds of customers, as on Day 1.

#### [day4#keys-in-sql] Store the keys as columns; then SQL joins them like any other key

*In SQL*

```sql
-- file: Lab 4.2 · step 5
SELECT b.account_no
FROM billing_k AS b
JOIN crm_k AS c USING (name_key, phone_key)
GROUP BY b.account_no
HAVING count(*) = 1;      -- 1,780 accounts
```

- Normalise once, when the data is loaded, not inside every query
- Use the same function on both sides, or the keys never compare

#### [day4#checkpoint-2] A rule that raised the match rate

*Checkpoint*

**Question:** A colleague adds a rule that removes every space from names. The match rate rises from 98.9% to 99.6%. What must you check before keeping the rule?

- A. Nothing: the rate went up
- B. That the rule runs fast on the whole file
- C. That the CRM has no spaces in its names
- D. That the new matches are the right customers

#### [day4#lab-4-2] Names that match

Lab 4.2 · 25 min

Count the billing accounts that match the CRM on exact text, find the character behind a near miss, normalise names and phones rule by rule, measure the match rate against the truth after each rule, and join on the keys in SQL with exactly one candidate per account.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_2_arabic_text.ipynb)

- [ ] Load the three files with the readers given (3 min)
- [ ] Exact text, and the characters of a near miss (5 min)
- [ ] A normalisation function, rule by rule (7 min)
- [ ] Match rates after each rule, checked against the truth (6 min)
- [ ] Keys as columns, joined in SQL (4 min)
- [ ] ✱ Stretch: Read the records that still do not match

### Session 3: Dates and time zones

#### [day4#s3] Dates and time zones

*Session 3*

- Convert Umm al-Qura Hijri dates to Gregorian and catch impossible ones
- Convert UTC timestamps to Saudi time with a time zone database
- Find the records whose day changes with the conversion

Course map: Day 4 of 4, session 3 of 4

#### [day4#umm-al-qura] The Umm al-Qura calendar is a table, not a formula

*Another calendar*

- Saudi Arabia's official Hijri calendar; months have 29 or 30 days
- The lengths come from **published tables**; an arithmetic Hijri calendar can differ by a day
- So a date such as **1448/03/30** can be impossible: that month has 29 days

```python
# file: python
from hijridate import Hijri
Hijri(1448, 2, 18).to_gregorian()
# 2026-08-01
Hijri(1448, 3, 1).month_length()
# 29
```

#### [day4#three-clocks] Three systems, three ways of writing the same moment

*Another clock*

| System | Writes | Means |
| --- | --- | --- |
| billing | 1448/02/18 | a Hijri date, no time |
| tracking app | 2026-08-02T16:56:11Z | UTC (Coordinated Universal Time), the world's reference clock: the Z says so |
| warehouse | 2026-08-02 19:56:11 | Saudi time, but nothing in the text says so |

A time's distance from UTC, such as plus three hours, is its offset. A time written without one is only correct inside the system that wrote it.

#### [day4#tz-database] Parse as UTC, convert to Saudi time, then take the day

*The method*

```python
# file: Lab 4.3 · to_saudi
utc = pd.to_datetime(scans.event_time_utc,
                     format="%Y-%m-%dT%H:%M:%SZ", utc=True)
saudi = utc.dt.tz_convert("Asia/Riyadh")
delivered_day = saudi.dt.date
```

- A time zone is a named region and its offset rules. Saudi time is UTC+03:00 all year, but write the zone (`Asia/Riyadh`), not "+3": the zone carries its rules
- Store and send ISO 8601, the international form for dates and times, with the offset: 2026-08-02T19:56:11+03:00

#### [day4#day-changed] Delivery days in UTC and in Saudi time

*Which day a delivery counts on*

- **58** of 2,558 promised shipments change day
- **13** of them change on-time status
- **0.5 pt** on-time rate overstated by the UTC day: 89.3% against 88.8%

58 deliveries land on the previous day in UTC, and 13 change on-time status. A delivery in the three hours after midnight, Saudi time, is the evening before in UTC: the UTC report looks better than the truth.

#### [day4#checkpoint-3] Which day was it delivered?

*Checkpoint*

**Question:** The tracking app records a delivery scan as 2026-10-04T22:30:00Z. The promise was 4 October. For the on-time report, which uses Saudi time, when was it delivered, and was it on time?

- A. 4 October, on time
- B. 5 October, late
- C. 4 October, three hours before the scan, on time
- D. It cannot be told without the warehouse time

#### [day4#lab-4-3] One calendar, one clock

Lab 4.3 · 25 min

Convert the billing file's Umm al-Qura dates to Gregorian and quarantine the impossible ones, convert UTC scan times to Saudi time, and find the shipments whose delivery day changed and what that does to on-time delivery.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_3_dates_time_zones.ipynb)

- [ ] Convert the Hijri invoice dates (7 min)
- [ ] Compare them with the shipment dates (4 min)
- [ ] Convert UTC scans to Saudi time (5 min)
- [ ] Shipments whose day changed, and on-time delivery (9 min)
- [ ] ✱ Stretch: Write every timestamp as ISO 8601 with its offset

### Session 4: Checks that stop a bad batch

#### [day4#s4] Checks that stop a bad batch

*Session 4*

- Declare a schema with type, range, set, key and reference rules
- Run it lazily and report every failing rule
- Decide between rejecting a load and quarantining rows

Course map: Day 4 of 4, session 4 of 4

#### [day4#daily-batch] A daily file arrives; once loaded, a bad row is in every report

*Every morning*

- **1 November.** 180 rows, all good.
- **2 November.** 184 rows: weights written "0.54kg", a fee "free", a year 2062, a hub H09, a status "creatd", repeated ids.
- **3 November.** 180 rows, no fee column.

Each defect is plausible in a real export. None of them makes a CSV reader fail.

#### [day4#five-kinds] A good batch passes five kinds of rule, each named by its failure

*What a good batch is*

| Kind | Rule for the daily file |
| --- | --- |
| structure | exactly the twelve columns |
| type | weight, fee, dates and times parse |
| range | weight above 0, at most 70 kg; created within the batch day; promised not before created |
| set | service, payment and status from fixed lists; hub a known hub |
| key | shipment_id in the MX form and not repeated |

#### [day4#pandera] A schema is a list of rules a program can run

*Declared, not coded*

```python
# file: Lab 4.4 · make_schema (part)
pa.DataFrameSchema({
    "dest_hub":  pa.Column(str, pa.Check.isin(HUBS,
                     error="dest_hub not a known hub")),
    "weight_kg": pa.Column(float, [
        pa.Check.gt(0,  error="weight_kg not above 0"),
        pa.Check.le(70, error="weight_kg above 70")], nullable=True),
    ...
}, checks=[pa.Check(no_repeated_id, name="shipment_id repeated")],
   strict=True, coerce=True)
```

`strict=True` rejects a missing or extra column; `error=` is what the report shows.

#### [day4#parse-first] Read as text, parse with a rule, then check ranges on what parsed

*The order of checks*

1. **1 · Read as text** no guessing; "0.54kg" stays as written
2. **2 · Parse** a value that does not parse is a type failure, with its rule
3. **3 · Validate** ranges, sets and keys on the typed values

> **Takeaway.** Each defect gets one reason: "0.54kg" is "not a number", not also "above 70".

#### [day4#lazy-report] One run reports all eight failing rules on 2 November

*Every failure in one report*

| Rule | Rows | Rule | Rows |
| --- | --- | --- | --- |
| shipment_id repeated | 8 | dest_hub not a known hub | 1 |
| weight_kg not a number | 3 | fee_sar not a number | 1 |
| created_at outside the batch day | 2 | status not in the allowed set | 1 |
| promised_date before created_at | 2 | weight_kg above 70 | 1 |

Without `lazy=True` the run stops at the first rule, and the producer fixes one problem a day.

#### [day4#reject-or-quarantine] Reject the file when the file is wrong; hold back rows when only rows are

*The decision*

- **Reject the batch.** A structure rule fails, or more than 10% of rows fail. Load nothing; tell the producer why. **3 November: no fee_sar column.**
- **Quarantine rows.** Load the good rows; hold the failing ones apart with their reasons, for the producer: a quarantine. **2 November: 18 of 184 rows held, 166 loaded.**

> **What goes wrong.** Choosing the line after seeing the batch. 18 of 184 is 9.8%, just under 10%: write the rule first, so the same file always gets the same verdict.

#### [day4#checkpoint-4] Quarantine or reject?

*Checkpoint*

**Question:** The 3 November file has 180 rows and every value in it passes its rule, but the fee_sar column is missing. What does the load do?

- A. Load it with fee_sar empty for every row
- B. Quarantine all 180 rows
- C. Reject the batch and tell the producer the column is missing
- D. Fill fee_sar from the average fee

#### [day4#lab-4-4] The batch that does not load

Lab 4.4 · 25 min

Declare a schema with type, range, key and reference rules, run it on a good and a defective daily file, report each failing rule, quarantine the failing rows with a reason, and reject the batch whose structure is wrong.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_4_batch_checks.ipynb)

- [ ] Declare the schema (8 min)
- [ ] Run it on the good file (3 min)
- [ ] Run it on the defective file and report each rule (6 min)
- [ ] Quarantine rows or reject the batch (8 min)
- [ ] ✱ Stretch: The same rules as plain assertions

#### [day4#wrap-up] Three things to keep

*Day 4 · wrap-up*

- **Choose a format by its reader.** Parquet for analysis, CSV with a dictionary for partners, JSON Lines for feeds; measure before you claim.
- **Keys, calendars, clocks.** Match on normalised keys with one candidate; convert Hijri with the official tables and UTC with the zone.
- **Stop a bad batch at the door.** Declared rules, every failure in one report, and a reject-or-quarantine decision written before the batch arrives.

#### [day4#next] The November operations brief, and its live rerun

*Capstone · the brief*

- `uv run python courier_data.py --capstone` writes a new extract: other customers, other volumes, other defects
- Scripts that rebuild every table from the raw files: a pipeline the integration engineer can rerun
- Ten questions for the head of network operations, a data dictionary with NDMO classification levels, a cleaning log, the validation report
- Customer ids pseudonymised, replaced by codes only the team can link back, in every published table
- Ten minutes of live rerun on a batch the assessor brings, then five minutes of questions

## Capstone: Capstone: the operations brief and its live rerun

A ten-minute live rerun on the assessor's batch, then five minutes of questions

#### [capstone#title] Capstone: the operations brief and its live rerun

*SDAIA Academy · SQL and Data Wrangling*

Capstone: A ten-minute live rerun on the assessor's batch, then five minutes of questions

Data & AI Foundations Track · 4 teaching days + capstone day · 10 min talk and demo · 5 min Q&A · FN-104

#### [capstone#agenda] How the day runs

*Capstone*

- **The brief and the rubric**: what is scored, and how the live rerun works
- **Final prep**: a clean clone, one full run, the README checked against it
- **Live reruns**: ten minutes each on the assessor's batch, then five minutes of questions
- **Review and closing**: what the reruns showed, the follow-up task, what next

#### [capstone#the-brief] Ten answers operations can trust, and a pipeline integration can rerun

*The November operations brief*

- **Tested SQL** for the ten questions: grain, NULLs, fan-out, ranking with ties, weeks, first attempts in time order
- **A dataframe pipeline** from the raw export to the analysis-ready table, with a cleaning log
- **Arabic text and dates:** billing matched to the CRM; Hijri and UTC converted

- **Validation rules** run on three daily batches: load, quarantine or reject, with reasons
- **A data dictionary** with an NDMO classification level for every column
- **Pseudonymised** customer ids in every published table

#### [capstone#live-rerun] A batch you have not seen, from a clean clone of your repository

*What the assessor runs*

```bash
# file: the live rerun
git clone <your repository> rerun && cd rerun
# the commands of your README, pointed at
# the assessor's folder, for example:
uv run python pipeline.py --raw <assessor's folder>
```

| Must show |
| --- |
| the ten answers, from this batch |
| the cleaning log: rows in, out and dropped, per rule |
| each daily batch: load, quarantine or reject, and why |

> **Clone it yourself first,** into a new folder. A path that exists only on your laptop fails the run.

#### [capstone#rubric] The rubric

*How the repository is scored*

| Item | Value |
| --- | --- |
| Answers against hidden references | 30% |
| Pipeline reruns from raw files | 20% |
| Validation rules | 20% |
| Arabic text and date handling | 15% |
| Documentation | 15% |

> **The repository is 70% of your result, the live rerun 30%.** To pass: 70% overall, with at least 60% on this rubric.

#### [capstone#format] Ten minutes of live rerun, then five minutes of questions

*Format*

- **3 · Run it.** Clean clone, the assessor's folder, one command. Talk while it runs.
- **4 · The answers.** The ten answers, and the query behind one the assessor picks.
- **3 · The batches.** Which batch loads, which rows are held and why, which is rejected.

> **Questions.** Five minutes on the checks that failed: what each rule caught, and what you would tell the producer.

#### [capstone#running-order] Who reruns when

*Running order*

| # | Participant | Query to explain |
| --- | --- | --- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |
| 6 |  |  |
| 7 |  |  |
| 8 |  |  |

#### [capstone#final-prep] Final prep · 20 minutes

*Before the first rerun*

Clone your repository into a new folder, run it once, and check the numbers against your README.

#### [capstone#now-presenting] Live rerun

*Now rerunning*

##### Questions

#### [capstone#review] What the reruns showed

*Trainer review*

- **Strongest patterns.** What several pipelines got right.
- **Common gaps.** What most would fix next.
- **One surprise.** Something nobody expected.

#### [capstone#what-next] The follow-up task, and where to go next

*After the course*

- **Follow-up task.** Within two weeks, generate December (`--seed 31 --month 2026-12`), rerun your pipeline, and explain every check that fails.
- **Keep the repository.** It is the evidence of your Foundations badge.
- **Next Academy course:** AE-306 Modern Data Engineering takes these skills to pipelines, data contracts, table formats and governance.

#### [capstone#thanks] Thank you

*SDAIA Academy*

SQL and Data Wrangling
