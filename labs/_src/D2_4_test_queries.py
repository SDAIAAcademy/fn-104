# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.4", "pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 2.4 · Ten queries on trial
#
# Day 2 · Session 4 (Testing queries) · 25 min. A colleague asked a chat assistant to write ten queries for the questions of the head
# of network operations. They all run. You test each one against an answer checked by hand, write a comparison that ignores
# row order and rounding, and record every fault with its class and a fixed query.
#
# **AI-off.** You test the assistant's work; you do not ask an assistant to test it.
#
# **Reference state.** `data/db/` through `M.db()`; the ten queries in `data/assistant_queries/`; the hand-checked
# answers in `data/reference/hand_checked.json`. No model is called: the queries are supplied as files.
#
# **Tasks**
# - [ ] 1 · Load the ten queries and the hand-checked answers (4')
# - [ ] 2 · Write a comparison that ignores order and rounding (7')
# - [ ] 3 · Run the tests and list the failures (4')
# - [ ] 4 · Classify each fault and fix the query (10')
# - [ ] ✱ Stretch · A five-row test table that exposes the fan-out on purpose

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
con = M.db()

# %% [markdown]
# ## 1 · Load the ten queries and the hand-checked answers (4')

# %%
QDIR = M.DATA / "assistant_queries"
queries = {p.stem: p.read_text(encoding="utf-8") for p in sorted(QDIR.glob("q*.sql"))}
expected = {k: pd.DataFrame(v) for k, v in M.reference("hand_checked").items()}
for k, sql in queries.items():
    print(k, sql.splitlines()[0])
M.check(len(queries) == 10 and set(queries) == set(expected), "ten queries, ten hand-checked answers")

# %% [markdown]
# ## 2 · Write a comparison that ignores order and rounding (7')
#
# Two results are equal when they have the same columns and the same rows, in any order, with numbers equal to
# two decimals. Dates compare as text (`YYYY-MM-DD`).
#
# ✏️ **Exercise** · Write `same(got, exp)` returning `(True, "")` or `(False, "a short reason")`: different shape,
# different columns, or the first differing row.

# %%
def normalise(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for c in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[c]):
            out[c] = out[c].dt.strftime("%Y-%m-%d")
        else:
            num = pd.to_numeric(out[c], errors="coerce")
            if num.notna().all():
                out[c] = num.astype(float).round(2)
            else:
                out[c] = out[c].astype(str)
    return out.sort_values(list(out.columns)).reset_index(drop=True)


def same(got: pd.DataFrame, exp: pd.DataFrame) -> tuple[bool, str]:
    # BEGIN SOLUTION
    if list(got.columns) != list(exp.columns):
        return False, f"columns {list(got.columns)} instead of {list(exp.columns)}"
    if len(got) != len(exp):
        return False, f"{len(got)} rows instead of {len(exp)}"
    g, e = normalise(got), normalise(exp)
    diff = (g != e).any(axis=1)
    if diff.any():
        i = int(diff.idxmax())
        return False, f"row {i}: {g.iloc[i].astype(str).tolist()} instead of {e.iloc[i].astype(str).tolist()}"
    return True, ""
    # END SOLUTION


# %%
probe = pd.DataFrame({"hub": ["H02", "H01"], "x": [1.004, 2.0]})
try:
    ok1, _ = same(probe, pd.DataFrame({"hub": ["H01", "H02"], "x": [2.0, 1.0]}))
    ok2, why = same(probe, pd.DataFrame({"hub": ["H01", "H02"], "x": [2.0, 1.5]}))
except NotImplementedError:
    def same(got, exp):  # the reference comparison, so the next cells run
        if list(got.columns) != list(exp.columns) or len(got) != len(exp):
            return False, "shape or columns differ"
        g, e = normalise(got), normalise(exp)
        d = (g != e).any(axis=1)
        return (not d.any(), "" if not d.any() else f"row {int(d.idxmax())} differs")
    ok1, _ = same(probe, pd.DataFrame({"hub": ["H01", "H02"], "x": [2.0, 1.0]}))
    ok2, why = same(probe, pd.DataFrame({"hub": ["H01", "H02"], "x": [2.0, 1.5]}))
M.check(ok1 and not ok2, f"order and rounding ignored; a real difference caught ({why})")

# %% [markdown]
# ## 3 · Run the tests and list the failures (4')

# %%
results = {}
for k, sql in queries.items():
    got = con.sql(sql).df()
    ok, why = same(got, expected[k])
    results[k] = ok
    print(f"{k}  {'PASS' if ok else 'FAIL'}  {why}")
failed = sorted(k for k, ok in results.items() if not ok)
M.check(failed == ["q02", "q03", "q04", "q06", "q08", "q09"], f"{len(failed)} of 10 fail: {', '.join(failed)}")

# %% [markdown]
# 🔍 Every failing query ran without an error. Which failure would a quick look at the numbers have caught, and
# which would not?

# %% [markdown]
# ## 4 · Classify each fault and fix the query (10')
#
# Classes: **fan-out**, **NULL comparison**, **date range**, **wrong grain**, **missing rows in a window**, **untrusted
# column**. For each failing query write the class, one sentence on the cause, and the fixed SQL.
#
# ✏️ **Exercise** · Fill `fault_log()`.

# %%
def fault_log() -> dict:
    # BEGIN SOLUTION
    return {
        "q02": ("fan-out", "joining attempts repeats each fee once per attempt",
                """SELECT dest_hub, sum(fee_sar) AS revenue FROM shipments WHERE status = 'delivered'
                   AND created_at >= DATE '2026-09-01' AND created_at < DATE '2026-10-01' GROUP BY 1 ORDER BY 1"""),
        "q03": ("NULL comparison", "delivered attempts have a NULL reason, and NULL <> 'refused' is UNKNOWN",
                "SELECT count(*) AS attempts FROM delivery_attempts WHERE failure_reason IS DISTINCT FROM 'refused'"),
        "q04": ("date range", "BETWEEN two equal dates keeps only the instant of midnight",
                """SELECT count(*) AS shipments FROM shipments
                   WHERE created_at >= DATE '2026-09-30' AND created_at < DATE '2026-10-01'"""),
        "q06": ("wrong grain", "couriers is one row per stint, and it counts stints that ended before 31 October",
                """SELECT hub_id, count(DISTINCT courier_id) AS couriers FROM couriers
                   WHERE valid_from <= DATE '2026-10-31' AND (valid_to IS NULL OR valid_to >= DATE '2026-10-31')
                   GROUP BY 1 ORDER BY 1"""),
        "q08": ("missing rows in a window", "the closed day has no row, so seven rows span eight days",
                """WITH days AS (SELECT CAST(d AS DATE) AS day FROM generate_series(DATE '2026-10-01', DATE '2026-10-31', INTERVAL 1 DAY) t(d)),
                   daily AS (SELECT CAST(a.attempted_at AS DATE) AS day, count(*) AS delivered
                             FROM delivery_attempts a JOIN shipments s USING (shipment_id)
                             WHERE a.outcome = 'delivered' AND s.dest_hub = 'H08' GROUP BY 1),
                   full_days AS (SELECT day, coalesce(delivered, 0) AS delivered FROM days LEFT JOIN daily USING (day))
                   SELECT day, round(avg(delivered) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS avg7
                   FROM full_days QUALIFY day = DATE '2026-10-13'"""),
        "q09": ("untrusted column", "attempt_no was renumbered for some shipments; the time order is the truth",
                """SELECT s.dest_hub, count(*) AS failed_first
                   FROM (SELECT * FROM delivery_attempts
                         QUALIFY row_number() OVER (PARTITION BY shipment_id ORDER BY attempted_at, attempt_id) = 1) a
                   JOIN shipments s USING (shipment_id) WHERE a.outcome = 'failed' GROUP BY 1 ORDER BY 1"""),
    }
    # END SOLUTION


# %%
try:
    log = fault_log()
except NotImplementedError:
    log = {}
    print("No fault log yet.")
fixed = 0
for k, (cls, cause, sql) in log.items():
    ok, why = same(con.sql(sql).df(), expected[k])
    fixed += ok
    print(f"{k}  {cls:26s} {'fixed' if ok else 'still wrong: ' + why}")
M.check(fixed == len(failed), f"{fixed} of {len(failed)} faults fixed")
if log:
    out = M.lab_dir("D2_4") / "fault_log.csv"
    pd.DataFrame([(k, c, w) for k, (c, w, _) in log.items()], columns=["query", "class", "cause"]).to_csv(out, index=False)
    print("saved", out.relative_to(M.LABS))

# %% [markdown]
# ## ✱ Stretch · A five-row test table
#
# A test with a known answer can be tiny. Build two shipments and three attempts by hand, run q02's logic on them,
# and show that it doubles the fee of the shipment tried twice.

# %%
def tiny_fan_out() -> tuple:
    # BEGIN SOLUTION
    import duckdb
    t = duckdb.connect()
    t.execute("CREATE TABLE s AS SELECT * FROM (VALUES ('A', 10.0), ('B', 20.0)) v(id, fee)")
    t.execute("CREATE TABLE a AS SELECT * FROM (VALUES ('A', 1), ('A', 2), ('B', 1)) v(id, n)")
    wrong = t.execute("SELECT sum(fee) FROM s JOIN a USING (id)").fetchall()[0][0]
    right = t.execute("SELECT sum(fee) FROM s").fetchall()[0][0]
    return wrong, right
    # END SOLUTION


try:
    print("joined, alone:", tiny_fan_out())
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Four of the ten queries pass. Does that make them right?
#    <details><summary>Answer</summary>They agree with one hand-checked answer on today's data. A test shows a fault; it
#    cannot prove there is none. Small hand-made cases with a known answer catch more.</details>
# 2. Why compare results without their row order?
#    <details><summary>Answer</summary>Without ORDER BY a result has no defined order; two right queries can return rows
#    in different orders.</details>
# 3. Which class of fault does an unusually high total suggest first?
#    <details><summary>Answer</summary>A fan-out: a join that repeats rows. Check the row count against the grain.</details>
#
# **Carry forward.** `artifacts/D2_4/fault_log.csv`. In the capstone, every assistant-written query needs a test like
# these.
