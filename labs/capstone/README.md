# Capstone · The November operations brief

The case organisation, a parcel courier company with eight hubs in six cities, has a new extract: November 2026, from the same systems as the course data but with other
customers, other volumes and other defects. The head of network operations wants ten answers she
can trust, and the integration engineer wants a pipeline he can rerun every month. You deliver both, individually, in a
public GitHub repository, then rerun it live on a batch the assessor brings.

## Get the extract

```bash
cd labs
uv run python courier_data.py --capstone          # writes capstone/raw/ (seed 2027, November 2026)
```

`capstone/raw/` then holds the same kinds of files as `data/`:

| Folder | What it holds |
|---|---|
| `db/` | the six operational tables as CSV, and `schema.sql` |
| `exports/` | the monthly dispatch export, with the same kinds of defects as Day 3 |
| `text/` | the CRM in UTF-8, the legacy billing file in Windows-1256, a partner file decoded twice |
| `dates/` | billing dates in Umm al-Qura Hijri, delivery scans in UTC |
| `daily/` | three daily batches for the first days of December |

## The ten questions

Answer each from the raw files, in a SQL file or a notebook that reruns from them, and report the answers in your
README.

1. Shipments per destination hub, cancelled ones excluded.
2. Delivered rate per hub: delivered over shipments that were not cancelled, in percent with one decimal.
3. First-attempt success per hub: tried shipments whose first attempt **in time order** was delivered.
4. Fee revenue per hub from delivered shipments, each fee counted once.
5. The three slowest routes per hub by average hours from creation to delivery, rounded to one decimal, with ties kept.
6. Deliveries per hub in the last full week of the month (Monday to Sunday), and the change from the week before.
7. Failed first attempts by failure reason, across all hubs.
8. Cash collected per hub: COD amounts of shipments delivered in November, by the delivery date in **Saudi time**.
9. The share of billing accounts (legacy and partner files) that match a CRM customer after your normalisation.
10. On-time rate per service: delivered on or before the promised date, by the delivery date in Saudi time (economy has no
    promise and is left out).

## What the repository holds

- `README.md` from [`TEMPLATE_README.md`](TEMPLATE_README.md): the ten answers, how to rerun, what you decided.
- The SQL (`queries.sql` or a notebook), each query tested against a small hand-checked case or a second query.
- The dataframe pipeline: one command or one notebook that goes from `capstone/raw/` to the analysis-ready tables.
- `data_dictionary.md`: every column of every table you produce, with its type, its meaning and its classification
  level (NDMO: Top Secret, Secret, Restricted, Public).
- `cleaning_log.csv`: one line per rule, with the rows it dropped or changed; rows in equal rows out plus dropped.
- The validation rules and the report of their run on the three daily batches: which batch loads, which rows are
  quarantined and why, which batch is rejected.
- Customer identifiers pseudonymised in every table you publish: no name, no phone, no address.

## The live rerun

Ten minutes, then five minutes of questions. The assessor gives you a folder written by the same generator with a
seed you have not seen. You run your pipeline on it from a clean clone, show the ten answers, and explain each
validation rule that fails. Make the raw folder a parameter of your pipeline (an argument or one variable at the top),
so pointing it at the assessor's folder is one change.

## Rubric

| Criterion | Weight |
|---|---|
| Answers against hidden references | 30 |
| Pipeline reruns from raw files | 20 |
| Validation rules | 20 |
| Arabic text and date handling | 15 |
| Documentation | 15 |

**AI policy.** Assistants may write queries and code in the capstone. Every assistant-written query must be tested
against a known answer, and the test is in the repository. Commit as you go: the commit history is read.

## After the course

The follow-up task, within two weeks: generate a second month (`uv run python courier_data.py --capstone --seed 31 --month 2026-12
--out capstone/raw_dec`), rerun your pipeline on it, and explain every check that fails.
