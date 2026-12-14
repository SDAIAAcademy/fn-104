# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.4", "pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 1.4 · Five hub questions, built in steps
#
# Day 1 · Session 4 (Grouping and common table expressions) · 25 min. The hub performance lead asks five questions about
# the eight hubs. You answer each with one query built from named steps (common table expressions), check the
# grain of each step as you go, and save the five queries in one file.
#
# **AI-off.** First attempt without an assistant.
#
# **Reference state.** `data/db/` through `M.db()`. Each answer is checked against a reference result.
#
# **Tasks**
# - [ ] 1 · Delivered rate per hub (5')
# - [ ] 2 · First-attempt success per hub (5')
# - [ ] 3 · Days from creation to delivery per hub (5')
# - [ ] 4 · Cash collected per hub in October (5')
# - [ ] 5 · Hubs where "address not found" is over a quarter of failures (5')
# - [ ] ✱ Stretch · All five answers in one table, one row per hub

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
REF = M.reference("d1_4_answers")
answers = {}


def compare(name: str, sql_fn, cols: list[str]):
    """Run one answer, compare it with the reference, keep the SQL for the file."""
    try:
        sql = sql_fn()
        got = con.sql(sql).df()[cols]
        answers[name] = sql
    except NotImplementedError:
        got = pd.DataFrame(REF[name])[cols]
    exp = pd.DataFrame(REF[name])[cols]
    got = got.sort_values(cols[0]).reset_index(drop=True)
    ok = got.shape == exp.shape and all(
        (got[c].astype(float) - exp[c].astype(float)).abs().max() < 0.01 if c != cols[0] else (got[c] == exp[c]).all()
        for c in cols)
    print(got.to_string(index=False))
    M.check(ok, f"{name} matches the reference")


# %% [markdown]
# ## 1 · Delivered rate per hub (5')
#
# Delivered shipments divided by all shipments that were not cancelled, per `dest_hub`, as a percentage with one
# decimal. Name the columns `dest_hub` and `delivered_pct`.
#
# ✏️ **Exercise** · Write `q1()`. Build it in steps: a CTE `live` (shipments that were not cancelled), then the
# grouped rate. `count(*) FILTER (WHERE …)` counts a subset inside a group.

# %%
def q1() -> str:
    # BEGIN SOLUTION
    return """
    WITH live AS (SELECT * FROM shipments WHERE status <> 'cancelled')
    SELECT dest_hub, round(100.0 * count(*) FILTER (WHERE status = 'delivered') / count(*), 1) AS delivered_pct
    FROM live GROUP BY dest_hub"""
    # END SOLUTION


# %%
compare("q1", q1, ["dest_hub", "delivered_pct"])

# %% [markdown]
# ## 2 · First-attempt success per hub (5')
#
# The share of tried shipments delivered on their only attempt: count the attempts per shipment first (one row per
# shipment), then group by hub. Columns `dest_hub`, `first_attempt_pct`.
#
# ✏️ **Exercise** · Write `q2()` with a CTE `per_shipment` whose grain is one row per tried shipment.

# %%
def q2() -> str:
    # BEGIN SOLUTION
    return """
    WITH per_shipment AS (
        SELECT shipment_id, count(*) AS attempts, bool_or(outcome = 'delivered') AS delivered
        FROM delivery_attempts GROUP BY shipment_id)
    SELECT s.dest_hub,
           round(100.0 * count(*) FILTER (WHERE p.attempts = 1 AND p.delivered) / count(*), 1) AS first_attempt_pct
    FROM per_shipment p JOIN shipments s USING (shipment_id)
    GROUP BY s.dest_hub"""
    # END SOLUTION


# %%
compare("q2", q2, ["dest_hub", "first_attempt_pct"])

# %% [markdown]
# ## 3 · Days from creation to delivery per hub (5')
#
# For delivered shipments: the average number of days between `created_at` and the delivered attempt, with two
# decimals (`epoch(a - b) / 86400` turns an interval into days). Columns `dest_hub`, `avg_days`.
#
# ✏️ **Exercise** · Write `q3()`.

# %%
def q3() -> str:
    # BEGIN SOLUTION
    return """
    WITH delivered AS (
        SELECT s.dest_hub, epoch(a.attempted_at - s.created_at) / 86400 AS days
        FROM shipments s JOIN delivery_attempts a USING (shipment_id)
        WHERE a.outcome = 'delivered')
    SELECT dest_hub, round(avg(days), 2) AS avg_days FROM delivered GROUP BY dest_hub"""
    # END SOLUTION


# %%
compare("q3", q3, ["dest_hub", "avg_days"])

# %% [markdown]
# 🔍 Why is joining to the attempts safe here, when it was not in Lab 1.3? (What is the grain after the filter?)

# %% [markdown]
# ## 4 · Cash collected per hub in October (5')
#
# Cash-on-delivery amounts of shipments delivered in October 2026 (the delivered attempt's date), per hub. Columns
# `dest_hub`, `cod_collected`.
#
# ✏️ **Exercise** · Write `q4()`.

# %%
def q4() -> str:
    # BEGIN SOLUTION
    return """
    WITH delivered_oct AS (
        SELECT s.dest_hub, s.cod_amount_sar
        FROM shipments s JOIN delivery_attempts a USING (shipment_id)
        WHERE a.outcome = 'delivered' AND s.payment = 'cod'
          AND a.attempted_at >= TIMESTAMP '2026-10-01' AND a.attempted_at < TIMESTAMP '2026-11-01')
    SELECT dest_hub, sum(cod_amount_sar) AS cod_collected FROM delivered_oct GROUP BY dest_hub"""
    # END SOLUTION


# %%
compare("q4", q4, ["dest_hub", "cod_collected"])

# %% [markdown]
# ## 5 · Hubs where "address not found" is over a quarter of failures (5')
#
# Per hub: failed attempts, and the percentage whose reason is `address_not_found`. Keep only the hubs above 25%.
# Columns `dest_hub`, `failed`, `address_pct`.
#
# ✏️ **Exercise** · Write `q5()`. The condition on a group goes in `HAVING`, not in `WHERE`.

# %%
def q5() -> str:
    # BEGIN SOLUTION
    return """
    WITH failed AS (
        SELECT s.dest_hub, a.failure_reason
        FROM delivery_attempts a JOIN shipments s USING (shipment_id)
        WHERE a.outcome = 'failed')
    SELECT dest_hub, count(*) AS failed,
           round(100.0 * count(*) FILTER (WHERE failure_reason = 'address_not_found') / count(*), 1) AS address_pct
    FROM failed GROUP BY dest_hub
    HAVING 100.0 * count(*) FILTER (WHERE failure_reason = 'address_not_found') / count(*) > 25"""
    # END SOLUTION


# %%
compare("q5", q5, ["dest_hub", "failed", "address_pct"])

# %%
out = M.lab_dir("D1_4") / "hub_questions.sql"
out.write_text("\n\n".join(f"-- {k}\n{v.strip()};" for k, v in answers.items()) + "\n", encoding="utf-8")
print(f"saved {len(answers)} queries to", out.relative_to(M.LABS))

# %% [markdown]
# ## ✱ Stretch · One row per hub
#
# Join the five answers into one table. Check its grain: eight rows, one per hub.

# %%
def hub_table() -> pd.DataFrame:
    # BEGIN SOLUTION
    t = con.sql(f"""
        WITH a1 AS ({q1()}), a2 AS ({q2()}), a3 AS ({q3()}), a4 AS ({q4()})
        SELECT * FROM a1 JOIN a2 USING (dest_hub) JOIN a3 USING (dest_hub) JOIN a4 USING (dest_hub)
        ORDER BY dest_hub""").df()
    assert len(t) == 8
    return t
    # END SOLUTION


try:
    print(hub_table().to_string(index=False))
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Why build a query from CTEs rather than one nested query?
#    <details><summary>Answer</summary>Each step has a name and a grain you can count on its own; a wrong number is
#    found by running the steps one at a time.</details>
# 2. Your rate filter `count(*) > 100` fails in WHERE. Why does it work in HAVING?
#    <details><summary>Answer</summary>WHERE filters rows before grouping, when no count exists yet; HAVING filters the
#    groups after.</details>
# 3. In q4, why does the date filter use the attempt's time and not `created_at`?
#    <details><summary>Answer</summary>Cash is collected when the shipment is delivered; a shipment created on 30
#    September and delivered on 2 October is October cash.</details>
#
# **Carry forward.** `artifacts/D1_4/hub_questions.sql`. Day 2 ranks and compares the same hubs over time.
