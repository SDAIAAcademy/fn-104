---
course: "SQL and Data Wrangling"
code: "FN-104"
version: "2027.2.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fn-104/index.html"
---

# SQL and Data Wrangling

لغة SQL ومعالجة البيانات وتجهيزها

Data & AI Foundations Track · 4 teaching days + capstone day · 26 hours · Level 100

Answer operations questions from data with tested SQL and clean dataframes, and show that every answer is right

Participants answer questions from data and show the answers are right. The case is a fictional courier company with synthetic shipments, hubs, couriers and delivery attempts. In an embedded analytical database they write joins, grouping and window functions, predicting each result first and catching fan-out and NULL errors. In a dataframe library they type, clean, reshape and join raw exports. At the boundary they handle delimited, JSON and columnar files, Arabic names normalised into matching keys, Hijri and Gregorian dates, time zones, and schema checks that stop a bad batch.

**Who it is for:** Beginners. Graduates and career changers entering the AI Engineering or Data Science track; computing and data graduates who pass the placement test skip the courses it covers.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

## The case study

**A parcel courier company.** A fictional courier company with eight hubs in six Saudi cities, delivering parcels to homes with prepaid and cash-on-delivery payment. Participants answer its operations team from six synthetic tables (hubs, routes, couriers, customers, shipments and delivery attempts, August to October 2026) and clean its raw exports: monthly dispatch files, a hand-kept hub sheet, a CRM in UTF-8 and a legacy billing file in a Windows Arabic code page, Hijri invoice dates, UTC scan times and daily batches. All data is synthetic and generated with a fixed seed, with planted problems that each lab finds.

## The course

### Day 1: Query with care

Slides: https://sdaiaacademy.github.io/fn-104/slides/day1.md

- **Session 1: Grain, keys and cardinality**
  - State the grain of a table as one sentence
  - Confirm a key by comparing rows with distinct, non-null key values
  - Find orphan rows with an anti join
  - [Lab 1.1: The grain sheet (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_1_grain_sheet.ipynb)
- **Session 2: Filters and NULL**
  - Predict the result of a filter on a column with NULLs
  - Explain three-valued logic, NOT IN over a NULL and = NULL
  - Rewrite a filter with IS NULL, IS DISTINCT FROM, COALESCE or NOT EXISTS
  - [Lab 1.2: Ten filters where NULL decides (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_2_null_filters.ipynb)
- **Session 3: Joins that do not double count**
  - Predict the row count of a join before running it
  - Recognise a fan-out in an inflated total
  - Use semi and anti joins for existence questions
  - [Lab 1.3: The revenue that counted twice (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_3_fan_out.ipynb)
- **Session 4: Grouping and common table expressions**
  - Group rows and filter groups with HAVING
  - Count subsets inside a group with FILTER
  - Build a query from named steps whose grain you check
  - [Lab 1.4: Five hub questions, built in steps (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_4_hub_ctes.ipynb)

### Day 2: Windows and checks

Slides: https://sdaiaacademy.github.io/fn-104/slides/day2.md

- **Session 1: Ranking and top-N**
  - Write a window with PARTITION BY and ORDER BY
  - Choose ROW_NUMBER, RANK or DENSE_RANK for a top-N with ties
  - Filter on a window result with a subquery or QUALIFY
  - [Lab 2.1: The three slowest routes per hub (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_1_slowest_routes.ipynb)
- **Session 2: Change over time**
  - Compute change from the previous period with LAG
  - Build a calendar spine so every day has a row
  - Choose a ROWS or RANGE frame for a moving average
  - [Lab 2.2: Week on week, seven days at a time (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_2_week_on_week.ipynb)
- **Session 3: Sequences of events**
  - Number events within a group by time
  - Take the first and last event of each sequence
  - Measure the gap between consecutive events with LEAD
  - [Lab 2.3: Attempts in order (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_3_attempt_sequences.ipynb)
- **Session 4: Testing queries**
  - Compare a query result with a known answer, ignoring row order
  - Classify a faulty query by the kind of fault
  - Record each fault and its fix in a log
  - [Lab 2.4: Ten queries on trial (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_4_test_queries.ipynb)

### Day 3: Wrangle with dataframes

Slides: https://sdaiaacademy.github.io/fn-104/slides/day3.md

- **Session 1: Loading and typing**
  - Load a file with explicit, nullable types
  - Parse day-first dates and formatted numbers
  - Record each type decision with its reason
  - [Lab 3.1: Typed from the start (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_1_typed_loading.ipynb)
- **Session 2: Missing values and duplicates**
  - Tell exact duplicates from key duplicates
  - Keep the latest row per key with a stated rule
  - Write a cleaning log that accounts for every dropped or changed row
  - [Lab 3.2: Duplicates, gaps and the cleaning log (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_2_duplicates_missing.ipynb)
- **Session 3: Reshape and join**
  - Melt a wide sheet into long form
  - Pivot long data into one row per entity and period
  - Join with validated cardinality and an indicator
  - [Lab 3.3: From a wide sheet to a checked join (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_3_reshape_join.ipynb)
- **Session 4: Same result, two engines**
  - Translate one cleaning step between SQL and a dataframe
  - Compare two results row by row with an outer join
  - Explain eager and lazy evaluation
  - [Lab 3.4: One step, two engines (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_4_two_engines.ipynb)

### Day 4: Formats, text and validation

Slides: https://sdaiaacademy.github.io/fn-104/slides/day4.md

- **Session 1: Choosing a file format**
  - Write one table in three formats
  - Measure size, read time and types kept
  - Recommend a format for a given use
  - [Lab 4.1: Three formats, measured (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_1_file_formats.ipynb)
- **Session 2: Arabic names as matching keys**
  - Explain from their characters why two spellings of one name are not equal in SQL or a dataframe
  - Normalise Arabic letters, marks, elongation and digits into keys kept beside the written values
  - Join on the keys in SQL, accept exactly one candidate per account and check the matches
  - [Lab 4.2: Names that match (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_2_arabic_text.ipynb)
- **Session 3: Dates and time zones**
  - Convert Umm al-Qura Hijri dates to Gregorian and catch impossible ones
  - Convert UTC timestamps to Saudi time with a time zone database
  - Find the records whose day changes with the conversion
  - [Lab 4.3: One calendar, one clock (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_3_dates_time_zones.ipynb)
- **Session 4: Checks that stop a bad batch**
  - Declare a schema with type, range, set, key and reference rules
  - Run it lazily and report every failing rule
  - Decide between rejecting a load and quarantining rows
  - [Lab 4.4: The batch that does not load (25 min)](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_4_batch_checks.ipynb)

### Capstone: Capstone: the operations brief and its live rerun

Slides: https://sdaiaacademy.github.io/fn-104/slides/capstone.md

## Capstone

An analysis-ready dataset and a ten-question operations brief for a new synthetic extract: tested SQL and a dataframe pipeline that rerun from raw files, a data dictionary, a cleaning log and validation rules, submitted as a public repository whose README reports the answers, then rerun live on a batch the assessor supplies

**What you submit:** A public GitHub repository whose README reports the ten answers of the operations brief, with the tested SQL, the dataframe pipeline that reruns from the raw files, the data dictionary, the cleaning log and the validation rules committed. Then a ten-minute live rerun on a batch the assessor supplies, with five minutes of questions on the checks that failed.

**Rubric:**

- Answers against hidden references: 30%
- Pipeline reruns from raw files: 20%
- Validation rules: 20%
- Arabic text and date handling: 15%
- Documentation: 15%

## Outcomes

- **LO1** Identify the grain and keys of each table and predict the row count of a join before running it, given a six-table courier schema (Awareness) Evidence: a grain sheet and ten join predictions, at least eight correct
- **LO2** Implement SQL queries with joins, grouping, common table expressions and window functions that answer operational questions, given twenty questions from the courier's operations team (Applied) Evidence: a query file that matches the hidden reference results on at least sixteen
- **LO3** Prepare an analysis-ready table from raw exports with a dataframe library, handling types, missing values, duplicates, dates and reshaping, given three months of shipment exports with seeded defects (Applied) Evidence: a notebook that reruns from the raw files and a cleaning log that accounts for every dropped or changed row
- **LO4** Apply Arabic text normalisation into matching keys, kept beside the written values, so that billing accounts and CRM customers match one to one, given names and phone numbers with letter variants, diacritics, elongation and Arabic-Indic digits (Applied) Evidence: a match-rate table before and after normalisation, with the rules applied
- **LO5** Configure schema and quality checks that reject or quarantine a bad batch with a reason, given a daily file with wrong types, out-of-range timestamps and duplicate keys (Applied) Evidence: a validation run that stops the load and reports each failing rule
- **LO6** Compare delimited, JSON Lines and columnar formats by size, read speed, types preserved and fitness for exchange, given the same shipment table written in three formats (Awareness) Evidence: a measured comparison table with a recommended format per use

## Tools

- **Embedded analytical SQL engine:** DuckDB, SQLite
- **Dataframe library:** pandas, Polars
- **Columnar files:** Apache Parquet, Apache Arrow files
- **Schema and data checks:** Pandera, JSON Schema, plain assertions
- **Text and calendar processing:** Python re and unicodedata modules, ICU libraries, including the Umm al-Qura calendar
- **Notebook environment:** JupyterLab, marimo

## Prerequisites

- FN-101 Python for Data and AI Work
- Writes Python functions that read files and loop over records
- Setup: a laptop CPU with uv, or Google Colab. No model, no key, no cloud account. Run 00_setup_check before Day 1 and the pre-work notebook 00_prework; see labs/README.md.

## Sources

### SQL and the embedded database

- [DuckDB documentation: window functions](https://duckdb.org/docs/stable/sql/functions/window_functions)
- [DuckDB documentation: the QUALIFY clause](https://duckdb.org/docs/stable/sql/query_syntax/qualify)
- [DuckDB documentation: NULL values](https://duckdb.org/docs/stable/sql/data_types/nulls)
- [DuckDB documentation: CSV import](https://duckdb.org/docs/stable/data/csv/overview)

### Dataframes and tidy data

- [pandas user guide: working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html)
- [pandas user guide: reshaping and pivot tables](https://pandas.pydata.org/docs/user_guide/reshaping.html)
- [pandas API reference: merge, with validate and indicator](https://pandas.pydata.org/docs/reference/api/pandas.merge.html)
- [Polars user guide: the lazy API](https://docs.pola.rs/user-guide/concepts/lazy-api/)
- [Hadley Wickham: Tidy Data, Journal of Statistical Software 59(10), 2014](https://www.jstatsoft.org/article/view/v059i10)

### Formats, text, calendars and validation

- [RFC 4180: Common Format and MIME Type for Comma-Separated Values (CSV) Files](https://www.rfc-editor.org/rfc/rfc4180)
- [JSON Lines](https://jsonlines.org/)
- [Apache Parquet documentation](https://parquet.apache.org/docs/)
- [Python documentation: codecs and standard encodings](https://docs.python.org/3/library/codecs.html)
- [Python documentation: unicodedata](https://docs.python.org/3/library/unicodedata.html)
- [Python documentation: zoneinfo](https://docs.python.org/3/library/zoneinfo.html)
- [The Unicode Standard: Arabic code chart (U+0600 to U+06FF)](https://www.unicode.org/charts/PDF/U0600.pdf)
- [hijridate: Hijri and Gregorian conversion on the Umm al-Qura calendar](https://hijridate.readthedocs.io/)
- [Pandera documentation](https://pandera.readthedocs.io/en/stable/)

### National references

- [Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf)
- [Implementing Regulation of the Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/ImplementingRegulationPersonalDataProtectionLaw.pdf)
- [NDMO Data Classification Policy](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf)
- [NDMO Data Management and Personal Data Protection Standards](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataManagementPersonalDataProtectionStandards.pdf)

---

SDAIA Academy · Data & AI Foundations Track · SQL and Data Wrangling

Course version 2027.2.0 · engine 1.0.3 · built 2026-12-15 · commit d664f95
