# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.4", "pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 1.3 · The revenue that counted twice
#
# Day 1 · Session 3 (Joins that do not double count) · 25 min. The hub performance lead sends a
# September fee revenue per hub that finance cannot reconcile. You predict the row count of ten joins before
# running them, find the one-to-many join that inflates his total, fix it, and list the shipments no courier tried.
#
# **AI-off.** Predictions and the first attempt at each query are your own.
#
# **Reference state.** `data/db/` through `M.db()`.
#
# **Tasks**
# - [ ] 1 · Run the hub performance lead's query and compare it with the shipments alone (4')
# - [ ] 2 · Predict the row count of ten joins, then run them (8')
# - [ ] 3 · Fix the revenue query (7')
# - [ ] 4 · Shipments that no courier tried: an anti join (6')
# - [ ] ✱ Stretch · Join attempts to the courier stint that was valid on the attempt's day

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

import courier as M
con = M.db()

# %% [markdown]
# ## 1 · Run the hub performance lead's query and compare it with the shipments alone (4')
#
# His query keeps only delivered shipments "by joining the attempts". Run it as he wrote it.

# %%
LEAD_QUERY = """
SELECT s.dest_hub, sum(s.fee_sar) AS revenue
FROM shipments s
JOIN delivery_attempts a ON a.shipment_id = s.shipment_id
WHERE s.status = 'delivered' AND s.created_at >= DATE '2026-09-01' AND s.created_at < DATE '2026-10-01'
GROUP BY s.dest_hub ORDER BY s.dest_hub
"""
lead = con.sql(LEAD_QUERY).df()
alone = con.sql("""SELECT sum(fee_sar) FROM shipments WHERE status = 'delivered'
                   AND created_at >= DATE '2026-09-01' AND created_at < DATE '2026-10-01'""").fetchall()[0][0]
print(lead.to_string(index=False))
print(f"The lead's total {lead.revenue.sum():,.2f} | the shipments alone {alone:,.2f}")

# %% [markdown]
# ## 2 · Predict the row count of ten joins, then run them (8')
#
# Use the row counts and your grain sheet from Lab 1.1. A join returns, for each left row, one row per matching
# right row: one-to-one keeps the count, one-to-many multiplies it, a left join keeps the left rows without a match.

# %%
for t in M.TABLES:
    print(f"{t:18s} {M.scalar(con, f'SELECT count(*) FROM {t}'):>7,}")
TRIED = M.scalar(con, "SELECT count(DISTINCT shipment_id) FROM delivery_attempts")
MOVERS = M.scalar(con, "SELECT count(*) FROM delivery_attempts WHERE courier_id IN "
                       "(SELECT courier_id FROM couriers GROUP BY ALL HAVING count(*) > 1)")
print(f"shipments with at least one attempt: {TRIED:,}")
print(f"attempts by the six couriers who moved hub: {MOVERS:,}")

JOINS = {
    "J1": "shipments s JOIN hubs h ON h.hub_id = s.dest_hub",
    "J2": "shipments s JOIN customers c USING (customer_id)",
    "J3": "shipments s JOIN routes r USING (route_id)",
    "J4": "shipments s JOIN delivery_attempts a USING (shipment_id)",
    "J5": "shipments s LEFT JOIN delivery_attempts a USING (shipment_id)",
    "J6": "delivery_attempts a JOIN couriers c USING (courier_id)",
    "J7": "routes r JOIN hubs h USING (hub_id)",
    "J8": "couriers c JOIN hubs h USING (hub_id)",
    "J9": "hubs h JOIN routes r USING (hub_id) JOIN couriers c ON c.hub_id = h.hub_id",
    "J10": "shipments s SEMI JOIN delivery_attempts a USING (shipment_id)",
}

# %% [markdown]
# ✏️ **Exercise** · Fill `join_predictions()`, one number per join. Then run the next cell.

# %%
def join_predictions() -> dict:
    # BEGIN SOLUTION
    return {"J1": 16987, "J2": 16987, "J3": 16987, "J4": 20185, "J5": 20185 + (16987 - TRIED),
            "J6": 20185 + MOVERS, "J7": 48, "J8": 102, "J9": 6 * 102, "J10": TRIED}
    # END SOLUTION


# %%
try:
    mine = join_predictions()
except NotImplementedError:
    mine = {}
actual = {k: M.scalar(con, f"SELECT count(*) FROM {j}") for k, j in JOINS.items()}
right = sum(mine.get(k) == v for k, v in actual.items())
for k, v in actual.items():
    print(f"{k:4s} {JOINS[k]:80s} predicted {str(mine.get(k)):>7s} actual {v:>7,}")
M.check(right >= 8, f"{right} of 10 right (the evidence for LO1 asks for at least eight)")
M.check(actual["J4"] > actual["J1"] and actual["J6"] > M.scalar(con, "SELECT count(*) FROM delivery_attempts"),
        "J4 and J6 fan out: one shipment has several attempts, one courier has several stints")

# %% [markdown]
# ## 3 · Fix the revenue query (7')
#
# ✏️ **Exercise** · Write `revenue_fixed()`: the same September revenue per hub, one fee per delivered shipment.
# Either drop the join (the status already says delivered) or keep it as a semi join (`EXISTS`).

# %%
def revenue_fixed() -> str:
    # BEGIN SOLUTION
    return """
    SELECT s.dest_hub, sum(s.fee_sar) AS revenue
    FROM shipments s
    WHERE s.status = 'delivered' AND s.created_at >= DATE '2026-09-01' AND s.created_at < DATE '2026-10-01'
      AND EXISTS (SELECT 1 FROM delivery_attempts a WHERE a.shipment_id = s.shipment_id)
    GROUP BY s.dest_hub ORDER BY s.dest_hub"""
    # END SOLUTION


# %%
try:
    fixed = con.sql(revenue_fixed()).df()
except NotImplementedError:
    import pandas as pd
    fixed = pd.DataFrame(M.reference("d1_3_revenue"))
both = lead.merge(fixed, on="dest_hub", suffixes=("_lead", "_fixed"))
both["inflated_by"] = both.revenue_lead - both.revenue_fixed
print(both.to_string(index=False))
M.check(abs(float(fixed.revenue.sum()) - float(alone)) < 0.01, f"the fixed total equals the shipments alone: {alone:,.2f}")

# %% [markdown]
# 🔍 Which hub is inflated most in riyals, and which as a share of its own total? Why those? (Failure rates do not
# explain it: compare the fees of the shipments tried more than once.)

# %% [markdown]
# ## 4 · Shipments that no courier tried: an anti join (6')
#
# ✏️ **Exercise** · Write `untried()`: the shipments with no delivery attempt, counted by status.

# %%
def untried() -> str:
    # BEGIN SOLUTION
    return """SELECT s.status, count(*) AS shipments
              FROM shipments s ANTI JOIN delivery_attempts a USING (shipment_id)
              GROUP BY ALL ORDER BY shipments DESC"""
    # END SOLUTION


# %%
try:
    u = con.sql(untried()).df()
except NotImplementedError:
    import pandas as pd
    u = pd.DataFrame(M.reference("d1_3_untried"))
print(u.to_string(index=False))
M.check(int(u.shipments.sum()) == actual["J5"] - actual["J4"],
        "the untried shipments are exactly the rows the left join adds (J5 minus J4)")
M.check(set(u.status) <= {"cancelled", "in_transit"}, "only cancelled and in-transit shipments were never tried")

# %% [markdown]
# ## ✱ Stretch · The courier stint valid on the attempt's day

# %%
def stint_join() -> int:
    # BEGIN SOLUTION
    return M.scalar(con, """SELECT count(*) FROM delivery_attempts a JOIN couriers c
                            ON c.courier_id = a.courier_id
                           AND CAST(a.attempted_at AS DATE) >= c.valid_from
                           AND (c.valid_to IS NULL OR CAST(a.attempted_at AS DATE) <= c.valid_to)""")
    # END SOLUTION


try:
    n = stint_join()
    M.check(n == M.scalar(con, "SELECT count(*) FROM delivery_attempts"), f"one stint per attempt: {n:,} rows")
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. A join of shipments to attempts gives 20,185 rows for 16,987 shipments. What does a sum of `fee_sar` over it count?
#    <details><summary>Answer</summary>Each fee once per attempt: a shipment tried three times is paid three times.</details>
# 2. When is a LEFT JOIN still a fan-out?
#    <details><summary>Answer</summary>Whenever the right side has several matches for one left row. LEFT only adds the
#    unmatched rows; it never removes duplicates.</details>
# 3. You need "shipments with at least one failed attempt". Join or EXISTS?
#    <details><summary>Answer</summary>EXISTS (a semi join): it keeps each shipment once whatever the number of
#    matches.</details>
#
# **Carry forward.** Your ten predictions are part of the LO1 evidence: copy the score into your grain sheet.
