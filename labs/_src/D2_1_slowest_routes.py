# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.4", "pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 2.1 · The three slowest routes per hub
#
# Day 2 · Session 1 (Ranking and top-N) · 25 min. The hub performance lead wants the three slowest delivery routes of each
# hub on his weekly screen. You compute the average delivery hours per route, rank the routes inside each hub with
# a window function, and find out what each ranking function does with a tie, because one hub has one.
#
# **AI-off.** First attempt at each query without an assistant.
#
# **Reference state.** `data/db/` through `M.db()`.
#
# **Tasks**
# - [ ] 1 · Average delivery hours per route (5')
# - [ ] 2 · The three slowest per hub with ROW_NUMBER (6')
# - [ ] 3 · RANK and DENSE_RANK: find the tie (7')
# - [ ] 4 · The same answer with QUALIFY, and the tie rule (7')
# - [ ] ✱ Stretch · The slowest route per region, not per hub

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
# ## 1 · Average delivery hours per route (5')
#
# Hours from `created_at` to the delivered attempt, averaged per route, **rounded to one decimal** as the lead's screen
# shows them. One row per route: `dest_hub`, `route_id`, `hours`.
#
# ✏️ **Exercise** · Write `route_hours()` and store its result as the table `route_hours`.

# %%
def route_hours() -> str:
    # BEGIN SOLUTION
    return """
    SELECT s.dest_hub, s.route_id,
           round(avg(epoch(a.attempted_at - s.created_at)) / 3600, 1) AS hours
    FROM shipments s JOIN delivery_attempts a USING (shipment_id)
    WHERE a.outcome = 'delivered'
    GROUP BY s.dest_hub, s.route_id"""
    # END SOLUTION


# %%
try:
    con.execute(f"CREATE OR REPLACE TABLE route_hours AS {route_hours()}")
except NotImplementedError:
    import pandas as pd
    ref = pd.DataFrame(M.reference("d2_1_route_hours"))
    con.execute("CREATE OR REPLACE TABLE route_hours AS SELECT * FROM ref")
n = M.scalar(con, "SELECT count(*) FROM route_hours")
M.check(n == 48, f"{n} routes, one row each")
print(con.sql("SELECT * FROM route_hours WHERE dest_hub = 'H03' ORDER BY hours DESC"))

# %% [markdown]
# ## 2 · The three slowest per hub with ROW_NUMBER (6')
#
# A window keeps every row and adds a value computed over its partition. `row_number() OVER (PARTITION BY dest_hub
# ORDER BY hours DESC)` numbers the routes of each hub from the slowest.
#
# ✏️ **Exercise** · Write `top3_row_number()`: the routes numbered 1 to 3 in each hub. A window cannot go in WHERE,
# so number in a CTE, then filter.

# %%
def top3_row_number() -> str:
    # BEGIN SOLUTION
    return """
    WITH ranked AS (
        SELECT *, row_number() OVER (PARTITION BY dest_hub ORDER BY hours DESC) AS rn FROM route_hours)
    SELECT dest_hub, route_id, hours, rn FROM ranked WHERE rn <= 3 ORDER BY dest_hub, rn"""
    # END SOLUTION


# %%
try:
    top_rn = con.sql(top3_row_number()).df()
except NotImplementedError:
    top_rn = con.sql("""SELECT * FROM (SELECT *, row_number() OVER (PARTITION BY dest_hub ORDER BY hours DESC) rn
                        FROM route_hours) WHERE rn <= 3 ORDER BY dest_hub, rn""").df()
print(top_rn[top_rn.dest_hub.isin(["H01", "H03"])].to_string(index=False))
M.check(len(top_rn) == 24, "24 rows: three per hub")

# %% [markdown]
# 🔍 Run the cell above twice. Is the third route of H03 always the same? What decides it?

# %% [markdown]
# ## 3 · RANK and DENSE_RANK: find the tie (7')
#
# ✏️ **Exercise** · Write `ranks()`: every route with `row_number`, `rank` and `dense_rank` over the same window.
# Then find the hub where the three functions disagree in the top three.

# %%
def ranks() -> str:
    # BEGIN SOLUTION
    return """
    SELECT dest_hub, route_id, hours,
           row_number() OVER w AS rn, rank() OVER w AS rnk, dense_rank() OVER w AS drnk
    FROM route_hours
    WINDOW w AS (PARTITION BY dest_hub ORDER BY hours DESC)
    ORDER BY dest_hub, rn"""
    # END SOLUTION


# %%
try:
    r = con.sql(ranks()).df()
except NotImplementedError:
    import pandas as pd
    r = pd.DataFrame(M.reference("d2_1_ranks"))
ties = r[(r.rnk <= 3) & (r.rn != r.rnk)]
print(r[r.dest_hub == "H03"].to_string(index=False))
tie_hubs = sorted(set(r[r.duplicated(["dest_hub", "hours"], keep=False) & (r.rnk <= 4)].dest_hub))
M.check(tie_hubs == ["H03"], f"the tie in the top three is in {tie_hubs}")

# %% [markdown]
# ## 4 · The same answer with QUALIFY, and the tie rule (7')
#
# DuckDB (and some other engines) filter on a window directly with `QUALIFY`, without a CTE.
#
# ✏️ **Exercise** · Write `top3_qualify()` with `rank()`, so tied routes are all kept, and write the tie rule in one
# sentence in the markdown cell below.

# %%
def top3_qualify() -> str:
    # BEGIN SOLUTION
    return """
    SELECT dest_hub, route_id, hours, rank() OVER (PARTITION BY dest_hub ORDER BY hours DESC) AS rnk
    FROM route_hours
    QUALIFY rnk <= 3
    ORDER BY dest_hub, rnk, route_id"""
    # END SOLUTION


# %%
try:
    top_q = con.sql(top3_qualify()).df()
except NotImplementedError:
    top_q = con.sql("""SELECT *, rank() OVER (PARTITION BY dest_hub ORDER BY hours DESC) rnk FROM route_hours
                       QUALIFY rnk <= 3 ORDER BY dest_hub, rnk, route_id""").df()
print(top_q[top_q.dest_hub == "H03"].to_string(index=False))
M.check(len(top_q) == 25 and (top_q.dest_hub == "H03").sum() == 4,
        "25 rows: H03 shows four routes because two tie for third")

# %% [markdown]
# *Tie rule* (one sentence): …

# %% [markdown]
# ## ✱ Stretch · The slowest route per region

# %%
def slowest_per_region() -> str:
    # BEGIN SOLUTION
    return """
    SELECT h.region, r.route_id, r.hours
    FROM route_hours r JOIN hubs h ON h.hub_id = r.dest_hub
    QUALIFY rank() OVER (PARTITION BY h.region ORDER BY r.hours DESC) = 1
    ORDER BY h.region"""
    # END SOLUTION


try:
    print(con.sql(slowest_per_region()))
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Two routes tie for third. Which function keeps both in a top three?
#    <details><summary>Answer</summary>`rank()` and `dense_rank()` give both the number 3; `row_number()` gives one 3 and
#    one 4, and which one gets 3 is not defined by the data.</details>
# 2. Why can a window not be used in WHERE?
#    <details><summary>Answer</summary>Windows are computed after WHERE and GROUP BY; filter on them in an outer query
#    or in QUALIFY.</details>
# 3. What is the difference between `rank()` and `dense_rank()` after a tie?
#    <details><summary>Answer</summary>After two routes tied at 3, `rank()` continues at 5 and `dense_rank()` at 4.</details>
#
# **Carry forward.** Nothing: Lab 2.2 starts from `M.db()`.
