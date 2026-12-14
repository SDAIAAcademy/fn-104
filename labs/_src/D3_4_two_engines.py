# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=18", "duckdb>=1.4", "polars>=1.30"]
# ///
# %% [markdown]
# # Lab 3.4 · One step, two engines
#
# Day 3 · Session 4 (Same result, two engines) · 25 min. The integration engineer wants the monthly delivered count per hub in the
# nightly SQL job; you have it in pandas. You write the same cleaning step in both, compare the two outputs row by
# row, find out why they disagree, make them agree on purpose, and read the plan of a lazy version.
#
# **AI-tutor.** An assistant may translate syntax for you; the comparison and the explanation are yours.
#
# **Reference state.** `data/reference/typed_exports.parquet` (the typed exports of Lab 3.1, before any cleaning).
#
# **Tasks**
# - [ ] 1 · The step in SQL (6')
# - [ ] 2 · The same step in pandas (6')
# - [ ] 3 · Compare the two row by row (6')
# - [ ] 4 · Fix both so they agree (4')
# - [ ] 5 · The step as a lazy plan (3')
# - [ ] ✱ Stretch · Time the three versions on the full exports

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/fn-104.git"
    if not Path("/content/fn-104").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/fn-104"], check=True)
    os.chdir("/content/fn-104/labs")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], check=True)
else:
    while not Path("courier.py").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import duckdb
import pandas as pd
import courier as M

PARQ = M.posix(M.REF / "typed_exports.parquet")
typed = pd.read_parquet(PARQ)
con = duckdb.connect()

# %% [markdown]
# **The step**, as both teams describe it: normalise the status (strip, lower case, spaces as `_`); keep one row per
# shipment, the one with the latest `updated_at`; count the delivered shipments per `hub_id` and month of
# `created_at` (`YYYY-MM`). Columns: `hub_id`, `month`, `delivered`.

# %% [markdown]
# ## 1 · The step in SQL (6')
#
# ✏️ **Exercise** · Write `step_sql()`. DuckDB reads the Parquet file in place: `FROM read_parquet('…')`.

# %%
def step_sql() -> str:
    # BEGIN SOLUTION
    return f"""
    WITH s AS (
        SELECT *, replace(lower(trim(status_raw)), ' ', '_') AS status
        FROM read_parquet('{PARQ}')),
    latest AS (
        SELECT * FROM s
        QUALIFY row_number() OVER (PARTITION BY shipment_id ORDER BY updated_at DESC) = 1)
    SELECT hub_id, strftime(created_at, '%Y-%m') AS month, count(*) AS delivered
    FROM latest WHERE status = 'delivered'
    GROUP BY ALL"""
    # END SOLUTION


# %%
try:
    by_sql = con.sql(step_sql()).df()
except NotImplementedError:
    by_sql = con.sql(f"""WITH s AS (SELECT *, replace(lower(trim(status_raw)), ' ', '_') AS status FROM read_parquet('{PARQ}')),
        latest AS (SELECT * FROM s QUALIFY row_number() OVER (PARTITION BY shipment_id ORDER BY updated_at DESC) = 1)
        SELECT hub_id, strftime(created_at, '%Y-%m') AS month, count(*) AS delivered FROM latest
        WHERE status = 'delivered' GROUP BY ALL""").df()
print(f"{len(by_sql)} rows, {int(by_sql.delivered.sum()):,} delivered")

# %% [markdown]
# ## 2 · The same step in pandas (6')
#
# ✏️ **Exercise** · Write `step_pandas(df)` with the same columns.

# %%
def step_pandas(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    d = df.assign(status=df.status_raw.str.strip().str.lower().str.replace(" ", "_", regex=False))
    d = d.sort_values("updated_at").drop_duplicates("shipment_id", keep="last")
    d = d[d.status == "delivered"].assign(month=d.created_at.dt.strftime("%Y-%m"))
    return d.groupby(["hub_id", "month"]).size().rename("delivered").reset_index()
    # END SOLUTION


# %%
try:
    by_pd = step_pandas(typed)
except NotImplementedError:
    d = typed.assign(status=typed.status_raw.str.strip().str.lower().str.replace(" ", "_", regex=False))
    d = d.sort_values("updated_at").drop_duplicates("shipment_id", keep="last")
    d = d[d.status == "delivered"].assign(month=d.created_at.dt.strftime("%Y-%m"))
    by_pd = d.groupby(["hub_id", "month"]).size().rename("delivered").reset_index()
print(f"{len(by_pd)} rows, {int(by_pd.delivered.sum()):,} delivered")

# %% [markdown]
# ## 3 · Compare the two row by row (6')
#
# ✏️ **Exercise** · Write `compare(a, b)`: an outer merge on `hub_id` and `month` (with `dropna=False` keys kept),
# returning only the rows that are missing on one side or whose counts differ.

# %%
def compare(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    a = a.assign(hub_id=a.hub_id.astype("string").fillna("<missing>"))
    b = b.assign(hub_id=b.hub_id.astype("string").fillna("<missing>"))
    j = a.merge(b, on=["hub_id", "month"], how="outer", suffixes=("_sql", "_pandas"), indicator=True)
    return j[(j["_merge"] != "both") | (j.delivered_sql != j.delivered_pandas)].sort_values(["hub_id", "month"])
    # END SOLUTION


# %%
try:
    diff = compare(by_sql, by_pd)
except NotImplementedError:
    a = by_sql.assign(hub_id=by_sql.hub_id.astype("string").fillna("<missing>"))
    b = by_pd.assign(hub_id=by_pd.hub_id.astype("string").fillna("<missing>"))
    j = a.merge(b, on=["hub_id", "month"], how="outer", suffixes=("_sql", "_pandas"), indicator=True)
    diff = j[(j["_merge"] != "both") | (j.delivered_sql != j.delivered_pandas)]
print(diff.to_string(index=False))
missing_rows = diff[diff.hub_id == "<missing>"]
M.check(len(missing_rows) == 3 and (missing_rows["_merge"] == "left_only").all(),
        "SQL keeps a group for the shipments with no hub; pandas groupby drops it")

# %% [markdown]
# 🔍 Two causes can make the engines disagree here: what each does with a missing group key, and what each does
# when two rows tie on `updated_at`. Which one did you see? Run the SQL cell again: can the second one change?

# %% [markdown]
# ## 4 · Fix both so they agree (4')
#
# Decide, then write the decision into both: derive the hub from the route (Lab 3.2's rule) so there is no missing
# key, and break ties on `updated_at` with the status rule (a final status beats `in_transit`).
#
# ✏️ **Exercise** · Write `step_sql_fixed()` and `step_pandas_fixed(df)`.

# %%
RANK_SQL = "CASE status WHEN 'delivered' THEN 3 WHEN 'returned' THEN 2 WHEN 'cancelled' THEN 1 ELSE 0 END"
RANK = {"in_transit": 0, "cancelled": 1, "returned": 2, "delivered": 3}


def step_sql_fixed() -> str:
    # BEGIN SOLUTION
    return f"""
    WITH s AS (
        SELECT * REPLACE (coalesce(hub_id, left(route_id, 3)) AS hub_id),
               replace(lower(trim(status_raw)), ' ', '_') AS status
        FROM read_parquet('{PARQ}')),
    latest AS (
        SELECT * FROM s
        QUALIFY row_number() OVER (PARTITION BY shipment_id ORDER BY updated_at DESC, {RANK_SQL} DESC) = 1)
    SELECT hub_id, strftime(created_at, '%Y-%m') AS month, count(*) AS delivered
    FROM latest WHERE status = 'delivered' GROUP BY ALL"""
    # END SOLUTION


def step_pandas_fixed(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    d = df.assign(status=df.status_raw.str.strip().str.lower().str.replace(" ", "_", regex=False),
                  hub_id=df.hub_id.fillna(df.route_id.str[:3]))
    d = d.assign(rank=d.status.map(RANK)).sort_values(["updated_at", "rank"]).drop_duplicates("shipment_id", keep="last")
    d = d[d.status == "delivered"].assign(month=d.created_at.dt.strftime("%Y-%m"))
    return d.groupby(["hub_id", "month"], dropna=False).size().rename("delivered").reset_index()
    # END SOLUTION


# %%
try:
    fixed_sql, fixed_pd = con.sql(step_sql_fixed()).df(), step_pandas_fixed(typed)
    left = compare(fixed_sql, fixed_pd)
    M.check(left.empty, "after the two decisions the engines agree on every row")
    ref_delivered = int((M.reference("clean_shipments").status == "delivered").sum())
    M.check(int(fixed_sql.delivered.sum()) == ref_delivered, f"{ref_delivered:,} delivered, as in the clean table")
except NotImplementedError:
    print("Step 4 not done yet.")

# %% [markdown]
# ## 5 · The step as a lazy plan (3')
#
# pandas runs each line at once (eager). Polars' `scan_parquet` builds a plan and runs it at `collect()`, after
# optimising it: it reads only the columns the plan needs and pushes the filter down. Read the plan.

# %%
import polars as pl

plan = (pl.scan_parquet(PARQ)
          .with_columns(status=pl.col("status_raw").str.strip_chars().str.to_lowercase().str.replace_all(" ", "_"),
                        hub_id=pl.coalesce("hub_id", pl.col("route_id").str.slice(0, 3)))
          .sort(["shipment_id", "updated_at"])
          .group_by("shipment_id").last()
          .filter(pl.col("status") == "delivered")
          .group_by("hub_id", pl.col("created_at").dt.strftime("%Y-%m").alias("month"))
          .agg(delivered=pl.len()))
print(plan.explain())
lazy = plan.collect().to_pandas()
print(f"lazy result: {len(lazy)} rows, {int(lazy.delivered.sum()):,} delivered")

# %% [markdown]
# 🔍 This plan has no tie rule. How many delivered does it count, and why might it differ from step 4?

# %% [markdown]
# ## ✱ Stretch · Time the three versions

# %%
def timings() -> dict:
    # BEGIN SOLUTION
    import time
    out = {}
    for name, fn in [("duckdb", lambda: con.sql(step_sql_fixed()).df()), ("pandas", lambda: step_pandas_fixed(typed)),
                     ("polars lazy", lambda: plan.collect())]:
        t0 = time.perf_counter()
        for _ in range(M.pick(5, 2)):
            fn()
        out[name] = round((time.perf_counter() - t0) / M.pick(5, 2) * 1000, 1)
    return out
    # END SOLUTION


try:
    print("milliseconds per run:", timings())
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. SQL's GROUP BY kept a row whose `hub_id` is NULL; pandas' `groupby` did not. Which is right?
#    <details><summary>Answer</summary>Neither by default: it is a decision. Derive the key, keep the group with
#    `dropna=False`, or drop and log the rows, and write the same decision in both engines.</details>
# 2. `row_number() … ORDER BY updated_at DESC` with two rows at the same time: which one is kept?
#    <details><summary>Answer</summary>Either; the order of ties is not defined. A tie-breaker makes it a rule.</details>
# 3. What does a lazy engine gain by seeing the whole plan first?
#    <details><summary>Answer</summary>It can read only the columns needed, filter early and skip work, because nothing runs
#    until `collect()`.</details>
#
# **Carry forward.** Nothing: Day 4 starts from `data/reference/clean_shipments.parquet` and the raw files.
