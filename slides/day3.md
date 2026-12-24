---
course: "SQL and Data Wrangling"
code: "FN-104"
version: "2027.7.2"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fn-104/slides/day3.html"
---

# SQL and Data Wrangling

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
