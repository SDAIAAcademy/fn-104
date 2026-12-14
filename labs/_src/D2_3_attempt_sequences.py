# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.4", "pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 2.3 · Attempts in order
#
# Day 2 · Session 3 (Sequences of events) · 25 min. Each shipment has one to three delivery attempts. The head of network operations wants the
# failed first attempts per hub, and the wait before a courier tries again. You put the attempts in time order,
# find out whether the `attempt_no` column can be trusted, and answer both questions.
#
# **AI-off.** First attempt at each query without an assistant.
#
# **Reference state.** `data/db/` through `M.db()`.
#
# **Tasks**
# - [ ] 1 · Number the attempts by time and compare with attempt_no (6')
# - [ ] 2 · The first attempt of each shipment (6')
# - [ ] 3 · Failed first attempts by hub (7')
# - [ ] 4 · Hours between the first and second attempt (6')
# - [ ] ✱ Stretch · Does the last attempt agree with the shipment's status?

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
REF = M.reference("d2_3")

# %% [markdown]
# ## 1 · Number the attempts by time and compare with attempt_no (6')
#
# ✏️ **Exercise** · Write `numbered()`: every attempt with `seq`, its position in time within its shipment
# (`row_number() OVER (PARTITION BY shipment_id ORDER BY attempted_at, attempt_id)`). Store it as `numbered`, then
# count the shipments where `seq` and `attempt_no` disagree.

# %%
def numbered() -> str:
    # BEGIN SOLUTION
    return """
    SELECT a.*, row_number() OVER (PARTITION BY shipment_id ORDER BY attempted_at, attempt_id) AS seq
    FROM delivery_attempts a"""
    # END SOLUTION


# %%
try:
    con.execute(f"CREATE OR REPLACE TABLE numbered AS {numbered()}")
except NotImplementedError:
    con.execute("""CREATE OR REPLACE TABLE numbered AS SELECT a.*, row_number() OVER
                   (PARTITION BY shipment_id ORDER BY attempted_at, attempt_id) AS seq FROM delivery_attempts a""")
bad = M.scalar(con, "SELECT count(DISTINCT shipment_id) FROM numbered WHERE seq <> attempt_no")
M.check(bad == REF["renumbered_shipments"], f"{bad} shipments have an attempt_no that disagrees with the time order")
print(con.sql("""SELECT shipment_id, attempt_no, seq, attempted_at, outcome FROM numbered
                 WHERE shipment_id IN (SELECT shipment_id FROM numbered WHERE seq <> attempt_no LIMIT 2)
                 ORDER BY shipment_id, attempted_at"""))

# %% [markdown]
# ## 2 · The first attempt of each shipment (6')
#
# ✏️ **Exercise** · Write `first_attempts()`: one row per tried shipment, its first attempt in time. Keep
# `shipment_id`, `outcome`, `failure_reason`, `attempted_at`.

# %%
def first_attempts() -> str:
    # BEGIN SOLUTION
    return "SELECT shipment_id, outcome, failure_reason, attempted_at FROM numbered WHERE seq = 1"
    # END SOLUTION


# %%
try:
    con.execute(f"CREATE OR REPLACE TABLE first_attempt AS {first_attempts()}")
except NotImplementedError:
    con.execute("CREATE OR REPLACE TABLE first_attempt AS SELECT shipment_id, outcome, failure_reason, attempted_at "
                "FROM numbered WHERE seq = 1")
n_first = M.scalar(con, "SELECT count(*) FROM first_attempt")
n_tried = M.scalar(con, "SELECT count(DISTINCT shipment_id) FROM delivery_attempts")
M.check(n_first == n_tried, f"{n_first:,} first attempts: one per tried shipment")

# %% [markdown]
# ## 3 · Failed first attempts by hub (7')
#
# ✏️ **Exercise** · Write `failed_first()`: per hub, the first attempts, the failed ones and `failed_pct` with one
# decimal. Then compare with the same count taken from `attempt_no = 1`.

# %%
def failed_first() -> str:
    # BEGIN SOLUTION
    return """
    SELECT s.dest_hub, count(*) AS first_attempts,
           count(*) FILTER (WHERE f.outcome = 'failed') AS failed,
           round(100.0 * failed / first_attempts, 1) AS failed_pct
    FROM first_attempt f JOIN shipments s USING (shipment_id)
    GROUP BY s.dest_hub ORDER BY s.dest_hub"""
    # END SOLUTION


# %%
try:
    ff = con.sql(failed_first()).df()
except NotImplementedError:
    ff = pd.DataFrame(REF["failed_first"])
by_no = con.sql("""SELECT s.dest_hub, count(*) FILTER (WHERE a.outcome = 'failed') AS failed_by_attempt_no
                   FROM delivery_attempts a JOIN shipments s USING (shipment_id) WHERE a.attempt_no = 1
                   GROUP BY 1 ORDER BY 1""").df()
both = ff.merge(by_no, on="dest_hub")
print(both.to_string(index=False))
M.check(int(ff.failed.sum()) == REF["failed_first_total"],
        f"{int(ff.failed.sum()):,} failed first attempts in time order; attempt_no = 1 says {int(by_no.failed_by_attempt_no.sum()):,}")

# %% [markdown]
# ## 4 · Hours between the first and second attempt (6')
#
# ✏️ **Exercise** · Write `retry_wait()`: per hub, the average hours from a failed first attempt to the next attempt,
# using `lead(attempted_at) OVER (PARTITION BY shipment_id ORDER BY attempted_at, attempt_id)`.

# %%
def retry_wait() -> str:
    # BEGIN SOLUTION
    return """
    WITH nxt AS (
        SELECT shipment_id, seq, outcome,
               epoch(lead(attempted_at) OVER (PARTITION BY shipment_id ORDER BY attempted_at, attempt_id)
                     - attempted_at) / 3600 AS hours_to_next
        FROM numbered)
    SELECT s.dest_hub, count(*) AS retried, round(avg(hours_to_next), 1) AS avg_hours
    FROM nxt JOIN shipments s USING (shipment_id)
    WHERE seq = 1 AND outcome = 'failed' AND hours_to_next IS NOT NULL
    GROUP BY s.dest_hub ORDER BY s.dest_hub"""
    # END SOLUTION


# %%
try:
    rw = con.sql(retry_wait()).df()
except NotImplementedError:
    rw = pd.DataFrame(REF["retry_wait"])
print(rw.to_string(index=False))
M.check(int(rw.retried.sum()) == REF["retried_total"], f"{int(rw.retried.sum()):,} failed first attempts had a second try")

# %% [markdown]
# 🔍 Some failed first attempts have no second try. Which shipments are they? (Look at their status.)

# %% [markdown]
# ## ✱ Stretch · The last attempt and the status
#
# The last attempt in time should be `delivered` for a delivered shipment and `failed` for a returned one.

# %%
def last_vs_status() -> pd.DataFrame:
    # BEGIN SOLUTION
    return con.sql("""
        SELECT s.status, l.outcome, count(*) AS shipments
        FROM (SELECT * FROM numbered QUALIFY seq = max(seq) OVER (PARTITION BY shipment_id)) l
        JOIN shipments s USING (shipment_id)
        GROUP BY ALL ORDER BY ALL""").df()
    # END SOLUTION


try:
    print(last_vs_status().to_string(index=False))
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Why number attempts by `attempted_at` rather than trust `attempt_no`?
#    <details><summary>Answer</summary>The counter is written by an application and can be wrong (a restart renumbered a
#    few shipments here); the time is what happened. Order by time, with a tie-breaker.</details>
# 2. Why add `attempt_id` after `attempted_at` in the window's ORDER BY?
#    <details><summary>Answer</summary>Two attempts with the same time would otherwise be numbered in an undefined order;
#    a unique tie-breaker makes the result repeatable.</details>
# 3. `lead()` returns NULL for some failed first attempts. Is that an error?
#    <details><summary>Answer</summary>No: those shipments have no later attempt yet (still in transit at the export).
#    Leave them out of the average and say how many.</details>
#
# **Carry forward.** Nothing: Lab 2.4 starts from `M.db()`.
