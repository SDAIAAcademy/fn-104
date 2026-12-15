---
course: "SQL and Data Wrangling"
code: "FN-104"
version: "2027.3.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fn-104/slides/day1.html"
---

# SQL and Data Wrangling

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

> **AI policy.** AI off for predictions, first attempts at query labs and the supervised check. A tutor on Days 3 and 4. In the capstone an assistant may write queries, each tested against a known answer.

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
- **21%** inflation, worst at City C5 South

The join added 35,985 riyals: every shipment with a second or third attempt paid its fee again. A join that repeats rows like this is a fan-out: more failures, more inflation.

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
