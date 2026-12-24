---
course: "SQL and Data Wrangling"
code: "FN-104"
version: "2027.7.3"
deck: "capstone"
day: 5
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fn-104/slides/capstone.html"
---

# SQL and Data Wrangling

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
