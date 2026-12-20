# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.4", "pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 2.2 · Week on week, seven days at a time
#
# Day 2 · Session 2 (Change over time) · 25 min. The head of network operations wants a daily delivery line per hub with a
# seven-day moving average, and the change of each week against the week before. You count deliveries per day,
# find the day one hub has no row at all, and see what that missing row does to a moving average.
#
# **AI-off.** First attempt at each query without an assistant.
#
# **Reference state.** `data/db/` through `M.db()`.
#
# **Tasks**
# - [ ] 1 · Deliveries per hub and day (5')
# - [ ] 2 · Find the missing day with a calendar spine (6')
# - [ ] 3 · A seven-day moving average, with and without the spine (7')
# - [ ] 4 · Weekly totals and week-on-week change (7')
# - [ ] ✱ Stretch · The same moving average with a RANGE frame of seven days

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
REF = M.reference("d2_2")

# %% [markdown]
# ## 1 · Deliveries per hub and day (5')
#
# ✏️ **Exercise** · Write `daily()`: one row per hub and day on which it delivered, with `dest_hub`, `day` (the date of
# the delivered attempt) and `delivered`. Store it as `daily`.

# %%
def daily() -> str:
    # BEGIN SOLUTION
    return """
    SELECT s.dest_hub, CAST(a.attempted_at AS DATE) AS day, count(*) AS delivered
    FROM delivery_attempts a JOIN shipments s USING (shipment_id)
    WHERE a.outcome = 'delivered'
    GROUP BY ALL"""
    # END SOLUTION


# %%
try:
    con.execute(f"CREATE OR REPLACE TABLE daily AS {daily()}")
except NotImplementedError:
    con.execute("""CREATE OR REPLACE TABLE daily AS SELECT s.dest_hub, CAST(a.attempted_at AS DATE) AS day, count(*) AS delivered
                   FROM delivery_attempts a JOIN shipments s USING (shipment_id) WHERE a.outcome = 'delivered' GROUP BY ALL""")
rows = con.sql("SELECT dest_hub, count(*) AS days FROM daily WHERE day <= DATE '2026-10-31' GROUP BY 1 ORDER BY 1").df()
print(rows.to_string(index=False))

# %% [markdown]
# 🔍 Do all eight hubs have the same number of rows? Which do not, and why might that be?

# %% [markdown]
# ## 2 · Find the missing day with a calendar spine (6')
#
# A **calendar spine** is one row per day per hub, built from a date series, whatever happened that day. Joined to
# the counts, it turns a missing day into a day with 0.
#
# ✏️ **Exercise** · Write `spine()`: every hub crossed with every day from `2026-08-03` to `2026-10-31`
# (`generate_series(DATE '…', DATE '…', INTERVAL 1 DAY)`), left-joined to `daily`, with `coalesce(delivered, 0)`.
# Store it as `daily_full`, then list the days with 0.

# %%
def spine() -> str:
    # BEGIN SOLUTION
    return """
    WITH days AS (SELECT CAST(d AS DATE) AS day
                  FROM generate_series(DATE '2026-08-03', DATE '2026-10-31', INTERVAL 1 DAY) t(d)),
         grid AS (SELECT h.hub_id AS dest_hub, days.day FROM hubs h CROSS JOIN days)
    SELECT g.dest_hub, g.day, coalesce(d.delivered, 0) AS delivered
    FROM grid g LEFT JOIN daily d USING (dest_hub, day)"""
    # END SOLUTION


# %%
try:
    con.execute(f"CREATE OR REPLACE TABLE daily_full AS {spine()}")
except NotImplementedError:
    con.execute("""CREATE OR REPLACE TABLE daily_full AS
        WITH days AS (SELECT CAST(d AS DATE) AS day FROM generate_series(DATE '2026-08-03', DATE '2026-10-31', INTERVAL 1 DAY) t(d))
        SELECT h.hub_id AS dest_hub, days.day, coalesce(x.delivered, 0) AS delivered
        FROM hubs h CROSS JOIN days LEFT JOIN daily x ON x.dest_hub = h.hub_id AND x.day = days.day""")
zero = con.sql("SELECT * FROM daily_full WHERE delivered = 0 ORDER BY day").df()
print(zero.to_string(index=False))
M.check(list(zero.dest_hub) == ["H08"] and str(zero.day.iloc[0])[:10] == "2026-10-07",
        "one hub-day had no delivery at all: City C6 on 7 October (the sandstorm closure)")

# %% [markdown]
# ## 3 · A seven-day moving average, with and without the spine (7')
#
# `avg(delivered) OVER (PARTITION BY dest_hub ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` averages the
# current row and the six rows before it. Rows, not days.
#
# ✏️ **Exercise** · Write `moving_avg(table)` returning `dest_hub`, `day`, `delivered`, `avg7` from either table.
# Compare City C6's values in the week after the closure.

# %%
def moving_avg(table: str) -> str:
    # BEGIN SOLUTION
    return f"""
    SELECT dest_hub, day, delivered,
           round(avg(delivered) OVER (PARTITION BY dest_hub ORDER BY day
                                      ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS avg7
    FROM {table}"""
    # END SOLUTION


# %%
try:
    gap = con.sql(moving_avg("daily")).df()
    full = con.sql(moving_avg("daily_full")).df()
except NotImplementedError:
    q = """SELECT dest_hub, day, delivered, round(avg(delivered) OVER (PARTITION BY dest_hub ORDER BY day
           ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS avg7 FROM {}"""
    gap, full = con.sql(q.format("daily")).df(), con.sql(q.format("daily_full")).df()
cmp = full.merge(gap, on=["dest_hub", "day"], how="left", suffixes=("_spine", "_gaps"))
week = cmp[(cmp.dest_hub == "H08") & (cmp.day.astype(str) >= "2026-10-06") & (cmp.day.astype(str) <= "2026-10-14")]
print(week[["day", "delivered_spine", "avg7_spine", "avg7_gaps"]].to_string(index=False))
oct13 = week[week.day.astype(str).str.startswith("2026-10-13")].iloc[0]
M.check(abs(oct13.avg7_spine - REF["avg7_spine_h08_oct13"]) < 0.01 and oct13.avg7_spine < oct13.avg7_gaps,
        f"on 13 October the spine gives {oct13.avg7_spine}, the gaps give {oct13.avg7_gaps}: a seven-row frame "
        "without the closed day reaches back eight days")

# %% [markdown]
# ## 4 · Weekly totals and week-on-week change (7')
#
# Weeks start on Monday (`date_trunc('week', day)`). Keep the 13 weeks that start from 3 August to 26 October;
# the last one ends on 1 November, a day after the export, so it has six days of data: say so beside its number.
#
# ✏️ **Exercise** · Write `weekly()`: per hub and week, `delivered`, the previous week's value with
# `lag(...) OVER (PARTITION BY dest_hub ORDER BY week)`, and `change_pct` with one decimal.

# %%
def weekly() -> str:
    # BEGIN SOLUTION
    return """
    WITH w AS (
        SELECT dest_hub, date_trunc('week', day) AS week, sum(delivered) AS delivered
        FROM daily_full WHERE day >= DATE '2026-08-03' AND day <= DATE '2026-11-01'
        GROUP BY ALL)
    SELECT dest_hub, week, delivered,
           lag(delivered) OVER (PARTITION BY dest_hub ORDER BY week) AS prev,
           round(100.0 * (delivered - prev) / prev, 1) AS change_pct
    FROM w ORDER BY dest_hub, week"""
    # END SOLUTION


# %%
try:
    wk = con.sql(weekly()).df()
except NotImplementedError:
    import pandas as pd
    wk = pd.DataFrame(REF["weekly"])
print(wk[wk.dest_hub == "H08"].to_string(index=False))
h08 = wk[wk.dest_hub == "H08"].set_index(wk[wk.dest_hub == "H08"].week.astype(str).str[:10])
M.check(abs(float(h08.loc["2026-10-05", "change_pct"]) - REF["h08_change_week_oct5"]) < 0.05,
        f"City C6's week of 5 October changed {h08.loc['2026-10-05', 'change_pct']}% against the week before")

# %% [markdown]
# 🔍 The first week of each hub has no previous week. What does `lag` return there, and what does the change become?

# %% [markdown]
# ## ✱ Stretch · A RANGE frame of seven days
#
# `RANGE BETWEEN INTERVAL 6 DAY PRECEDING AND CURRENT ROW` counts days, not rows. On the table *with* gaps, does it
# give the same averages as the ROWS frame on the spine?

# %%
def range_avg() -> str:
    # BEGIN SOLUTION
    return """
    WITH averaged AS (
        SELECT dest_hub, day, round(sum(delivered) OVER (PARTITION BY dest_hub ORDER BY day
                     RANGE BETWEEN INTERVAL 6 DAY PRECEDING AND CURRENT ROW) / 7.0, 2) AS avg7_range
        FROM daily WHERE dest_hub = 'H08')
    SELECT dest_hub, day, avg7_range
    FROM averaged WHERE day BETWEEN DATE '2026-10-06' AND DATE '2026-10-14'
    ORDER BY day"""
    # END SOLUTION


try:
    print(con.sql(range_avg()))
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. A seven-row moving average runs over a table with one missing day. How many days does it cover?
#    <details><summary>Answer</summary>Eight, for the six rows after the gap: the frame counts rows, and the missing
#    day has no row.</details>
# 2. Why does `avg(...)` over a RANGE frame still differ from the spine's average?
#    <details><summary>Answer</summary>`avg` divides by the rows it finds (six around the gap), not by seven days; sum
#    over seven days, or use the spine.</details>
# 3. What does `lag` give for a hub's first week?
#    <details><summary>Answer</summary>NULL: there is no earlier row in the partition, so the change is NULL too, which
#    is honest. Do not replace it with 0.</details>
#
# **Carry forward.** Nothing: Lab 2.3 starts from `M.db()`.
