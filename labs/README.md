# SQL and Data Wrangling: labs

Hands-on notebooks for the SDAIA Academy course **FN-104 SQL and Data Wrangling**. Every lab answers a question of
**a parcel courier company (شركة توصيل طرود)**, the case organisation: fictional, with eight hubs in six Saudi cities. Each lab starts from a
supplied reference state, so none depends on an earlier one, and each has a solution in `solutions/`.

No lab uses a model, an API key or a cloud account. A laptop CPU or a Colab CPU runtime is enough.

## Quick start

**Google Colab**
1. Open a notebook from the [course page](https://sdaiaacademy.github.io/fn-104/), or directly:
   `https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/<notebook>.ipynb`.
2. Run the first cell. It clones this repository and installs `requirements-colab.txt`.

**Local**
```bash
git clone https://github.com/SDAIAAcademy/fn-104
cd fn-104/labs
uv sync                        # creates the environment from pyproject.toml (uv.lock pins every version)
uv run jupyter lab
```

Before Day 1, run [`00_setup_check.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/00_setup_check.ipynb)
(packages, data and a smoke test), then do the pre-work,
[`00_prework.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/00_prework.ipynb):
five select-and-filter exercises and an entry quiz.

**Quick mode.** `MX_QUICK=1` makes the timing cells (Labs 3.4 and 4.1) run fewer repeats. Every answer the labs
check stays the same.

## Notebooks

| Unit | Session | Notebook |
|---|---|---|
| Day 1 | Session 1 · Grain, keys and cardinality | [`D1_1_grain_sheet.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_1_grain_sheet.ipynb) |
| Day 1 | Session 2 · Filters and NULL | [`D1_2_null_filters.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_2_null_filters.ipynb) |
| Day 1 | Session 3 · Joins that do not double count | [`D1_3_fan_out.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_3_fan_out.ipynb) |
| Day 1 | Session 4 · Grouping and common table expressions | [`D1_4_hub_ctes.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D1_4_hub_ctes.ipynb) |
| Day 2 | Session 1 · Ranking and top-N | [`D2_1_slowest_routes.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_1_slowest_routes.ipynb) |
| Day 2 | Session 2 · Change over time | [`D2_2_week_on_week.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_2_week_on_week.ipynb) |
| Day 2 | Session 3 · Sequences of events | [`D2_3_attempt_sequences.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_3_attempt_sequences.ipynb) |
| Day 2 | Session 4 · Testing queries | [`D2_4_test_queries.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D2_4_test_queries.ipynb) |
| Day 3 | Session 1 · Loading and typing | [`D3_1_typed_loading.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_1_typed_loading.ipynb) |
| Day 3 | Session 2 · Missing values and duplicates | [`D3_2_duplicates_missing.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_2_duplicates_missing.ipynb) |
| Day 3 | Session 3 · Reshape and join | [`D3_3_reshape_join.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_3_reshape_join.ipynb) |
| Day 3 | Session 4 · Same result, two engines | [`D3_4_two_engines.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D3_4_two_engines.ipynb) |
| Day 4 | Session 1 · Choosing a file format | [`D4_1_file_formats.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_1_file_formats.ipynb) |
| Day 4 | Session 2 · Arabic names as matching keys | [`D4_2_arabic_text.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_2_arabic_text.ipynb) |
| Day 4 | Session 3 · Dates and time zones | [`D4_3_dates_time_zones.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_3_dates_time_zones.ipynb) |
| Day 4 | Session 4 · Checks that stop a bad batch | [`D4_4_batch_checks.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_4_batch_checks.ipynb) |

The notebooks are generated from the percent-format sources in `_src/` by `_tools/py2nb.py`
(`uv run python _tools/py2nb.py` from `labs/`), which also writes the solutions to `solutions/`. Edit the sources,
not the notebooks. Each exercise is a function; until it is written, the cell after it uses the reference result, so
the notebook always runs to its last cell.

Every lab writes its outputs under `artifacts/<lab>/`, so the shared data in `data/` never changes. Delete
`artifacts/` before running the course's `academy check`, which reports files it does not know under `labs/`.

## The twenty questions

[`twenty_questions.sql`](twenty_questions.sql) lists twenty questions of the operations team, drawn from the labs of
Days 1 and 2. Write one query under each question, then score the file from `labs/`:

```bash
uv run python _tools/check_twenty.py            # or: uv run python _tools/check_twenty.py my_queries.sql
```

A result matches when it has the columns the question names and the same rows as the reference; row order, column
names and differences below 0.01 are ignored. Sixteen of twenty is the evidence for the course's second outcome.
Each query stands alone and types in no date, because the assessor reruns the file on a database written by the
generator with a seed nobody has seen (`--db` and `--reference`; the reference queries are not in this repository).

## The case study: the courier company

Synthetic and deterministic (`courier_data.py`, fixed seed), covering August to October 2026; no real customer,
phone or address. 16,987 shipments, 20,185 delivery attempts, 96 couriers and 4,000 customers.

| Data | Folder | Contents |
|---|---|---|
| Operations database | `data/db/` | six tables as CSV with `schema.sql`; `courier.db()` loads them into DuckDB (Days 1 and 2) |
| Assistant-written queries | `data/assistant_queries/` | the ten queries tested in Lab 2.4 |
| Dispatch exports | `data/raw/exports/` | three monthly exports with planted defects (Day 3) |
| Hub KPI sheet | `data/raw/hub_kpis_wide.csv` | the wide spreadsheet of Lab 3.3 |
| Text files | `data/raw/text/` | the CRM in UTF-8, legacy billing in Windows-1256, a partner file decoded twice (Lab 4.2) |
| Dates | `data/raw/dates/` | invoice dates in Umm al-Qura Hijri, delivery scans in UTC (Lab 4.3) |
| Daily batches | `data/raw/daily/` | 1, 2 and 3 November: a good file, a defective one, one with a missing column (Lab 4.4) |
| Reference states | `data/reference/` | the results each lab checks against and starts from, and `planted.json`, the list of planted defects |

## Helpers

| File | What it is |
|---|---|
| `courier.py` | paths, `db()` (a fresh DuckDB connection with the six tables), `check`, `reference`, `lab_dir`, `rows`, `scalar`, `reference_daily_schema` |
| `courier_data.py` | regenerates the data (`uv run python courier_data.py --force`) or writes a capstone extract (`--capstone`) |
| `_tools/make_reference.py` | rewrites `data/reference/` from the data (`uv run python _tools/make_reference.py [day1 … day4]`) |
| `_tools/check_twenty.py` | scores a query file against the twenty questions |

## The capstone

The brief, the ten questions and the rubric are in [`capstone/`](capstone/README.md).

## Windows

- **Long folder paths.** If an install or an import fails with "The filename or extension is too long", run
  `git config core.longpaths true` and keep the environment in a short folder: set `UV_PROJECT_ENVIRONMENT` to a
  short path (for example a folder at the root of your drive) before `uv sync`.
- **Arabic in a terminal.** A script run in a Windows console may fail to print Arabic (`UnicodeEncodeError`): set
  `PYTHONUTF8=1` first. Notebooks are not affected.
