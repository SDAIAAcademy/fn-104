<!-- academy:title -->
# SQL and Data Wrangling

لغة SQL ومعالجة البيانات وتجهيزها

Data & AI Foundations Track · SDAIA Academy · FN-104 · Level 100

Answer operations questions from data with tested SQL and clean dataframes, and show that every answer is right

Participants answer questions from data and show the answers are right. The case is a fictional courier company with synthetic shipments, hubs, couriers and delivery attempts. In an embedded analytical database they write joins, grouping and window functions, predicting each result first and catching fan-out and NULL errors. In a dataframe library they type, clean, reshape and join raw exports. At the boundary they handle delimited, JSON and columnar files, Arabic names normalised into matching keys, Hijri and Gregorian dates, time zones, and schema checks that stop a bad batch.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/fn-104/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Identify the grain and keys of each table and predict the row count of a join before running it, given a six-table courier schema | Awareness | a grain sheet and ten join predictions, at least eight correct |
| LO2 | Implement SQL queries with joins, grouping, common table expressions and window functions that answer operational questions, given twenty questions from the courier's operations team | Applied | a query file that matches the hidden reference results on at least sixteen |
| LO3 | Prepare an analysis-ready table from raw exports with a dataframe library, handling types, missing values, duplicates, dates and reshaping, given three months of shipment exports with seeded defects | Applied | a notebook that reruns from the raw files and a cleaning log that accounts for every dropped or changed row |
| LO4 | Apply Arabic text normalisation and encoding repair so that names and addresses match across sources, given customer records in UTF-8 and a legacy code page, with letter variants, diacritics and Arabic-Indic digits | Applied | a match-rate table before and after normalisation, with the rules applied |
| LO5 | Configure schema and quality checks that reject or quarantine a bad batch with a reason, given a daily file with wrong types, out-of-range timestamps and duplicate keys | Applied | a validation run that stops the load and reports each failing rule |
| LO6 | Compare delimited, JSON Lines and columnar formats by size, read speed, types preserved and fitness for exchange, given the same shipment table written in three formats | Awareness | a measured comparison table with a recommended format per use |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | Query with care | Grain, keys and cardinality; Filters and NULL; Joins that do not double count; Grouping and common table expressions | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Windows and checks | Ranking and top-N; Change over time; Sequences of events; Testing queries | [`slides/day2.html`](slides/day2.html) |
| Day 3 | Wrangle with dataframes | Loading and typing; Missing values and duplicates; Reshape and join; Same result, two engines | [`slides/day3.html`](slides/day3.html) |
| Day 4 | Formats, text and validation | Choosing a file format; Arabic names as matching keys; Dates and time zones; Checks that stop a bad batch | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone: the operations brief and its live rerun |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**Mirsal Express.** Mirsal Express is a fictional courier company with eight hubs in six Saudi cities, delivering parcels to homes with prepaid and cash-on-delivery payment. Participants answer its operations team from six synthetic tables (hubs, routes, couriers, customers, shipments and delivery attempts, August to October 2026) and clean its raw exports: monthly dispatch files, a hand-kept hub sheet, a CRM in UTF-8 and a legacy billing file in a Windows Arabic code page, Hijri invoice dates, UTC scan times and daily batches. All data is synthetic and generated with a fixed seed, with planted problems that each lab finds. The generator is `labs/mirsal_data.py` (seed 104); it also writes each capstone extract.

<!-- academy:labs -->
## Labs

Every lab is a notebook in `labs/`. Open it in Google Colab from the course page, or run it locally with `uv`. Exercises raise `NotImplementedError` until they are done; the reference versions are in `labs/solutions/`.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | The grain sheet | [`D1_1_grain_sheet.ipynb`](labs/D1_1_grain_sheet.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_1_grain_sheet.ipynb) |
| 1.2 | Day 1 · Session 2 | Ten filters where NULL decides | [`D1_2_null_filters.ipynb`](labs/D1_2_null_filters.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_2_null_filters.ipynb) |
| 1.3 | Day 1 · Session 3 | The revenue that counted twice | [`D1_3_fan_out.ipynb`](labs/D1_3_fan_out.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_3_fan_out.ipynb) |
| 1.4 | Day 1 · Session 4 | Five hub questions, built in steps | [`D1_4_hub_ctes.ipynb`](labs/D1_4_hub_ctes.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_4_hub_ctes.ipynb) |
| 2.1 | Day 2 · Session 1 | The three slowest routes per hub | [`D2_1_slowest_routes.ipynb`](labs/D2_1_slowest_routes.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_1_slowest_routes.ipynb) |
| 2.2 | Day 2 · Session 2 | Week on week, seven days at a time | [`D2_2_week_on_week.ipynb`](labs/D2_2_week_on_week.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_2_week_on_week.ipynb) |
| 2.3 | Day 2 · Session 3 | Attempts in order | [`D2_3_attempt_sequences.ipynb`](labs/D2_3_attempt_sequences.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_3_attempt_sequences.ipynb) |
| 2.4 | Day 2 · Session 4 | Ten queries on trial | [`D2_4_test_queries.ipynb`](labs/D2_4_test_queries.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_4_test_queries.ipynb) |
| 3.1 | Day 3 · Session 1 | Typed from the start | [`D3_1_typed_loading.ipynb`](labs/D3_1_typed_loading.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_1_typed_loading.ipynb) |
| 3.2 | Day 3 · Session 2 | Duplicates, gaps and the cleaning log | [`D3_2_duplicates_missing.ipynb`](labs/D3_2_duplicates_missing.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_2_duplicates_missing.ipynb) |
| 3.3 | Day 3 · Session 3 | From a wide sheet to a checked join | [`D3_3_reshape_join.ipynb`](labs/D3_3_reshape_join.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_3_reshape_join.ipynb) |
| 3.4 | Day 3 · Session 4 | One step, two engines | [`D3_4_two_engines.ipynb`](labs/D3_4_two_engines.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_4_two_engines.ipynb) |
| 4.1 | Day 4 · Session 1 | Three formats, measured | [`D4_1_file_formats.ipynb`](labs/D4_1_file_formats.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_1_file_formats.ipynb) |
| 4.2 | Day 4 · Session 2 | Names that match | [`D4_2_arabic_text.ipynb`](labs/D4_2_arabic_text.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_2_arabic_text.ipynb) |
| 4.3 | Day 4 · Session 3 | One calendar, one clock | [`D4_3_dates_time_zones.ipynb`](labs/D4_3_dates_time_zones.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_3_dates_time_zones.ipynb) |
| 4.4 | Day 4 · Session 4 | The batch that does not load | [`D4_4_batch_checks.ipynb`](labs/D4_4_batch_checks.ipynb) · [Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_4_batch_checks.ipynb) |
<!-- /academy:labs -->

## Capstone

An analysis-ready dataset and a ten-question operations brief for a new synthetic extract: tested SQL and a dataframe pipeline that rerun from raw files, a data dictionary, a cleaning log and validation rules, submitted as a public repository whose README reports the answers, then rerun live on a batch the assessor supplies

**Submission:** a public GitHub repository whose README reports the ten answers of the operations brief, with the tested SQL, the dataframe pipeline that reruns from the raw files, the data dictionary, the cleaning log and the validation rules committed. Then a ten-minute live rerun on a batch the assessor supplies, with five minutes of questions on the checks that failed. The brief, the rubric and the starter are in [`labs/capstone/`](labs/capstone/README.md).

**Rubric:** answers against hidden references 30, pipeline reruns from raw files 20, validation rules 20, Arabic text and date handling 15, documentation 15.

## How the course is assessed

- A supervised check without AI: predict-the-result and write-the-query items in a locked console (30%).
- The capstone repository (50%), scored on the rubric above.
- The live rerun on the assessor's batch, with the failing checks explained (20%).

Passing needs 70% overall and at least 60% on the supervised check. The live rerun uses data the participant has not seen, and the commit history and the cleaning log are read. Certificate: completion with assessed work.

**AI policy.** AI off for predictions, for the first attempt at each query lab and for the supervised check. An assistant may tutor in the dataframe and format labs. In the capstone it may write queries, and every assistant-written query must be tested against a known answer.

**The twenty questions.** `labs/twenty_questions.sql` holds twenty questions of the operations team from Days 1 and 2. A participant's query file is scored with `labs/_tools/check_twenty.py`; sixteen matching results are the evidence for LO2, and the assessor can rerun the file on data the participant has not seen.

**Pre-work and follow-up.** Before Day 1: the select-and-filter exercises of `labs/00_prework.ipynb`, ending in an entry quiz. After the course: rerun the capstone pipeline on a second month and explain every failing check.

## Prerequisites

- FN-101 Python for Data and AI Work
- Writes Python functions that read files and loop over records

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Embedded analytical SQL engine:** DuckDB, SQLite
- **Dataframe library:** pandas, Polars
- **Columnar files:** Apache Parquet, Apache Arrow files
- **Schema and data checks:** Pandera, JSON Schema, plain assertions
- **Text and calendar processing:** Python re and unicodedata modules, ICU libraries, including the Umm al-Qura calendar
- **Notebook environment:** JupyterLab, marimo
<!-- /academy:tools -->

<!-- academy:sources -->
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
<!-- /academy:sources -->

### National references

- Personal Data Protection Law and its implementing regulations: https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf and https://sdaia.gov.sa/en/SDAIA/about/Documents/ImplementingRegulationPersonalDataProtectionLaw.pdf
- NDMO Data Classification Policy: https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf
- NDMO Data Management and Personal Data Protection Standards: https://sdaia.gov.sa/en/SDAIA/about/Documents/DataManagementPersonalDataProtectionStandards.pdf
