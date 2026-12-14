# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=18", "duckdb>=1.4"]
# ///
# %% [markdown]
# # Lab 3.2 · Duplicates, gaps and the cleaning log
#
# Day 3 · Session 2 (Missing values and duplicates) · 25 min. The typed exports hold more rows than the courier company has
# shipments. You remove the copies the overlapping exports made, keep the latest update of each shipment, choose a
# treatment for each missing field, and write a cleaning log in which every row is accounted for.
#
# **AI-tutor.** An assistant may explain; the rules and the log are yours.
#
# **Reference state.** `data/reference/typed_exports.parquet`, the typed exports as Lab 3.1 produces them.
#
# **Tasks**
# - [ ] 1 · Exact duplicates from overlapping exports (5')
# - [ ] 2 · Key duplicates: keep the latest update (7')
# - [ ] 3 · A treatment for each missing field (6')
# - [ ] 4 · The cleaning log adds up (7')
# - [ ] ✱ Stretch · Rows that tie on update time: a rule that breaks the tie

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

import pandas as pd
import courier as M

typed = M.reference("typed_exports")  # the supplied reference state: the same for everyone
REF = M.reference("d3")
LOG = []  # (rule, rows_before, rows_after, rows_changed, note)
print(f"{len(typed):,} rows, {typed.shipment_id.nunique():,} distinct shipments")

# %% [markdown]
# ## 1 · Exact duplicates from overlapping exports (5')
#
# Each monthly export also holds the first day of the next month, so those shipments appear in two files. Apart
# from `source_file`, the two rows are identical.
#
# ✏️ **Exercise** · Write `drop_exact(df)`: drop rows identical on every column except `source_file`, keep the first.

# %%
def drop_exact(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    return df.drop_duplicates(subset=[c for c in df.columns if c != "source_file"], keep="first")
    # END SOLUTION


# %%
try:
    step1 = drop_exact(typed)
except NotImplementedError:
    step1 = typed.drop_duplicates(subset=[c for c in typed.columns if c != "source_file"])
LOG.append(("drop exact copies from overlapping exports", len(typed), len(step1), 0, "first day of each month exported twice"))
M.check(len(typed) - len(step1) == REF["exact_duplicates"], f"{len(typed) - len(step1)} exact copies dropped")

# %% [markdown]
# ## 2 · Key duplicates: keep the latest update (7')
#
# Some shipments still appear more than once, with different statuses: the export holds their history. The grain
# we want is one row per shipment, its latest state. Normalise the status first: the export writes `Delivered `,
# `DELIVERED`, `In Transit` …
#
# ✏️ **Exercise** · Write `latest(df)`: add `status` (stripped, lower case, spaces as `_`), then keep the row with
# the latest `updated_at` per `shipment_id`.

# %%
def latest(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    out = df.copy()
    out["status"] = out.status_raw.str.strip().str.lower().str.replace(" ", "_", regex=False)
    return out.sort_values(["shipment_id", "updated_at"], kind="stable").drop_duplicates("shipment_id", keep="last")
    # END SOLUTION


# %%
try:
    step2 = latest(step1)
except NotImplementedError:
    step2 = step1.assign(status=step1.status_raw.str.strip().str.lower().str.replace(" ", "_", regex=False))
    step2 = step2.sort_values(["shipment_id", "updated_at"], kind="stable").drop_duplicates("shipment_id", keep="last")
LOG.append(("keep the latest update per shipment", len(step1), len(step2), 0, "earlier status rows of the same shipment"))
print(step2.status.value_counts().to_string())
M.check(len(step2) == REF["rows_clean"], f"{len(step2):,} rows: one per shipment")
M.check(set(step2.status) <= {"delivered", "returned", "in_transit", "cancelled"}, "four statuses, one spelling each")

# %% [markdown]
# 🔍 Compare the status counts with the operations database (`M.db()`, table `shipments`). Are a few in transit here
# that the database says were delivered? The stretch explains why.

# %% [markdown]
# ## 3 · A treatment for each missing field (6')
#
# | Field | Missing as | Treatment |
# |---|---|---|
# | `hub_id` | empty | derive it: the first three characters of `route_id` are the hub |
# | `weight_kg` | empty, `n/a`, `-1` | keep missing, add a flag `weight_missing`; no invented weight |
# | `cod_sar` | empty, or `0` | both mean "no cash on delivery": make the zeros missing too |
#
# ✏️ **Exercise** · Write `treat_missing(df)` returning the frame and a dict of how many values each rule changed.

# %%
def treat_missing(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    out = df.copy()
    # BEGIN SOLUTION
    hub_missing = out.hub_id.isna()
    out.loc[hub_missing, "hub_id"] = out.loc[hub_missing, "route_id"].str[:3]
    cod_zero = out.cod_sar == 0
    out.loc[cod_zero, "cod_sar"] = pd.NA
    out["weight_missing"] = out.weight_kg.isna()
    return out, {"hub derived from route": int(hub_missing.sum()), "COD 0 made missing": int(cod_zero.sum()),
                 "weight flagged missing": int(out.weight_missing.sum())}
    # END SOLUTION


# %%
try:
    step3, changed = treat_missing(step2)
except NotImplementedError:
    step3 = step2.copy()
    m = step3.hub_id.isna(); step3.loc[m, "hub_id"] = step3.loc[m, "route_id"].str[:3]
    z = step3.cod_sar == 0; step3.loc[z, "cod_sar"] = pd.NA
    step3["weight_missing"] = step3.weight_kg.isna()
    changed = {"hub derived from route": int(m.sum()), "COD 0 made missing": int(z.sum()),
               "weight flagged missing": int(step3.weight_missing.sum())}
for rule, n in changed.items():
    LOG.append((rule, len(step3), len(step3), n, ""))
print(changed)
M.check(step3.hub_id.notna().all() and (step3.cod_sar.fillna(1) != 0).all(), "no hub missing, no COD written as 0")

# %% [markdown]
# ## 4 · The cleaning log adds up (7')
#
# A cleaning log lets someone else audit every decision: rows in, rows out, rows changed, per rule. Its first
# invariant: the rows that entered equal the rows that left plus the rows each rule dropped.
#
# ✏️ **Exercise** · Write `log_table(LOG)` as a DataFrame with a `dropped` column, and check the invariant.

# %%
def log_table(log: list) -> pd.DataFrame:
    # BEGIN SOLUTION
    t = pd.DataFrame(log, columns=["rule", "rows_before", "rows_after", "rows_changed", "note"])
    t["dropped"] = t.rows_before - t.rows_after
    return t
    # END SOLUTION


# %%
try:
    log = log_table(LOG)
except NotImplementedError:
    log = pd.DataFrame(LOG, columns=["rule", "rows_before", "rows_after", "rows_changed", "note"])
    log["dropped"] = log.rows_before - log.rows_after
print(log.to_string(index=False))
M.check(len(typed) == len(step3) + int(log.dropped.sum()),
        f"{len(typed):,} in = {len(step3):,} out + {int(log.dropped.sum()):,} dropped")
out = M.lab_dir("D3_2")
log.to_csv(out / "cleaning_log.csv", index=False)
step3.to_parquet(out / "clean_shipments.parquet", index=False)
print("saved", (out / "cleaning_log.csv").relative_to(M.LABS))

# %% [markdown]
# ## ✱ Stretch · Rows that tie on update time
#
# For a few shipments two rows carry the same `updated_at` and different statuses. "Keep the last" then keeps
# whichever came last in the file. Break the tie with a rule: a final status (delivered, returned, cancelled) wins
# over `in_transit`. Then compare with the database.

# %%
RANK = {"in_transit": 0, "cancelled": 1, "returned": 2, "delivered": 3}


def latest_with_rule(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    out = df.copy()
    out["status"] = out.status_raw.str.strip().str.lower().str.replace(" ", "_", regex=False)
    out["rank"] = out.status.map(RANK)
    return out.sort_values(["shipment_id", "updated_at", "rank"]).drop_duplicates("shipment_id", keep="last")
    # END SOLUTION


try:
    ruled = latest_with_rule(step1)
    db = M.db().sql("SELECT shipment_id, status AS db_status FROM shipments").df()
    for name, frame in [("keep last", step2), ("with the rule", ruled)]:
        diff = frame.merge(db, on="shipment_id").query("status != db_status")
        print(f"{name:14s} disagrees with the database on {len(diff)} shipments")
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Why are the overlapping rows exact duplicates, while the history rows are key duplicates?
#    <details><summary>Answer</summary>The overlap is the same record exported twice; the history rows are different
#    records (other status, other time) about the same shipment. The first are dropped; the second need a rule.</details>
# 2. Why derive the hub from the route instead of dropping the rows with no hub?
#    <details><summary>Answer</summary>The route id carries the hub, so the value is known, not guessed; dropping would
#    lose 279 real shipments.</details>
# 3. What does the invariant "in = out + dropped" catch?
#    <details><summary>Answer</summary>A rule that removed rows without being logged, the most common way a cleaning
#    step hides a decision.</details>
#
# **Carry forward.** `artifacts/D3_2/clean_shipments.parquet` and `cleaning_log.csv`; Lab 3.3 starts from the
# supplied `data/reference/clean_shipments.parquet`.
