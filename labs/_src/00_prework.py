# %% [markdown]
# # Pre-work · Select and filter
#
# Before Day 1, about 60 minutes. Day 1 starts from the questions that SELECT and WHERE answer badly; this notebook
# makes sure everyone can write them. Five short exercises on the tables of a parcel courier company (the case organisation), then an entry quiz of five
# questions. Run `00_setup_check.ipynb` first.
#
# **AI policy.** Do the exercises yourself: they are the entry level the course assumes.
#
# **Tasks**
# - [ ] 1 · Columns and rows
# - [ ] 2 · Filter with WHERE
# - [ ] 3 · Sort and limit
# - [ ] 4 · Count and group
# - [ ] 5 · Read a CSV file with pandas
# - [ ] Entry quiz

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
print(con.sql("SELECT * FROM hubs").df().to_string(index=False))

# %% [markdown]
# ## 1 · Columns and rows
#
# `SELECT` names the columns, `FROM` the table. Each exercise is a function that returns the SQL text; the cell
# after it runs the query and checks the result.
#
# ✏️ **Exercise** · The id, the destination hub and the service of every shipment.

# %%
def q1() -> str:
    # BEGIN SOLUTION
    return "SELECT shipment_id, dest_hub, service FROM shipments"
    # END SOLUTION


# %%
try:
    r = con.sql(q1()).df()
    M.check(list(r.columns) == ["shipment_id", "dest_hub", "service"] and len(r) == 16987,
            f"{len(r):,} rows, three columns")
except NotImplementedError:
    print("Exercise 1 not attempted")

# %% [markdown]
# ## 2 · Filter with WHERE
#
# ✏️ **Exercise** · Express shipments to City C3 North (`H03`) that were delivered.

# %%
def q2() -> str:
    # BEGIN SOLUTION
    return "SELECT * FROM shipments WHERE dest_hub = 'H03' AND service = 'express' AND status = 'delivered'"
    # END SOLUTION


# %%
try:
    r = con.sql(q2()).df()
    want = M.scalar(con, "SELECT count(*) FROM shipments WHERE dest_hub='H03' AND service='express' AND status='delivered'")
    M.check(len(r) == want and set(r.dest_hub) == {"H03"}, f"{len(r):,} delivered express shipments to H03")
except NotImplementedError:
    print("Exercise 2 not attempted")

# %% [markdown]
# ## 3 · Sort and limit
#
# ✏️ **Exercise** · The five heaviest shipments: id and weight, heaviest first.

# %%
def q3() -> str:
    # BEGIN SOLUTION
    return "SELECT shipment_id, weight_kg FROM shipments WHERE weight_kg IS NOT NULL ORDER BY weight_kg DESC LIMIT 5"
    # END SOLUTION


# %%
try:
    r = con.sql(q3()).df()
    top = M.scalar(con, "SELECT max(weight_kg) FROM shipments")
    w = r.weight_kg.astype(float)
    M.check(len(r) == 5 and w.iloc[0] == float(top) and w.is_monotonic_decreasing,
            f"five rows, heaviest {top} kg first")
except NotImplementedError:
    print("Exercise 3 not attempted")

# %% [markdown]
# 🔍 Without `WHERE weight_kg IS NOT NULL`, where do shipments with no weight appear in DuckDB's descending order?
# Try it. Day 1 Session 2 is about such rows.

# %% [markdown]
# ## 4 · Count and group
#
# ✏️ **Exercise** · Shipments per status, the largest group first, with the columns `status` and `n`.

# %%
def q4() -> str:
    # BEGIN SOLUTION
    return "SELECT status, count(*) AS n FROM shipments GROUP BY status ORDER BY n DESC"
    # END SOLUTION


# %%
try:
    r = con.sql(q4()).df()
    M.check(r.n.sum() == 16987 and r.status.iloc[0] == "delivered", f"{len(r)} statuses; delivered is the largest")
    print(r.to_string(index=False))
except NotImplementedError:
    print("Exercise 4 not attempted")

# %% [markdown]
# ## 5 · Read a CSV file with pandas
#
# ✏️ **Exercise** · Read `data/db/hubs.csv` into a DataFrame (pandas' table in memory, one type per column) and return the English names of the hubs in the
# Western region, as a sorted list.

# %%
def western_hubs() -> list:
    # BEGIN SOLUTION
    hubs = pd.read_csv(M.DB / "hubs.csv")
    return sorted(hubs.loc[hubs.region == "Western", "name_en"])
    # END SOLUTION


# %%
try:
    names = western_hubs()
    want = sorted(r[0] for r in M.rows(con, "SELECT name_en FROM hubs WHERE region = 'Western'"))
    M.check(names == want, f"Western hubs: {', '.join(names)}")
except NotImplementedError:
    print("Exercise 5 not attempted")

# %% [markdown]
# ## Entry quiz
#
# Five questions. Return the letter of each answer from `answers()`, as `{1: "a", 2: "c", ...}`, then run the next cell for your score. Four of five is
# the entry level; below that, redo the exercise each question names.
#
# 1. *(Exercise 2)* `WHERE dest_hub = 'H03' OR dest_hub = 'H04' AND status = 'delivered'` returns: **a** delivered
#    shipments of H03 and H04; **b** every H03 shipment and the delivered H04 ones; **c** nothing.
# 2. *(Exercise 4)* `SELECT dest_hub, count(*) FROM shipments` without `GROUP BY` in DuckDB: **a** one count per hub;
#    **b** an error, because `dest_hub` is neither grouped nor aggregated; **c** the total count.
# 3. *(Exercise 3)* `ORDER BY fee_sar DESC LIMIT 1` returns: **a** the cheapest shipment; **b** one of the most
#    expensive shipments; **c** the first shipment in the table.
# 4. *(Exercise 1)* `count(weight_kg)` and `count(*)` differ when: **a** some weights are NULL; **b** some weights are
#    0; **c** never.
# 5. *(Exercise 5)* `pd.read_csv` reads the column `phone` (`0551234567`) by default as: **a** text; **b** a whole
#    number, without the leading 0; **c** a date.

# %%
def answers() -> dict:
    # BEGIN SOLUTION
    return {1: "b", 2: "b", 3: "b", 4: "a", 5: "b"}
    # END SOLUTION

# %%
import hashlib

try:
    ANSWERS = answers()
except NotImplementedError:
    ANSWERS = {}

KEY = {1: "92eb5ffee6ae2fec3ad71c777531578f", 2: "92eb5ffee6ae2fec3ad71c777531578f",
       3: "92eb5ffee6ae2fec3ad71c777531578f", 4: "0cc175b9c0f1b6a831c399e269772661",
       5: "92eb5ffee6ae2fec3ad71c777531578f"}
score = sum(hashlib.md5(str(ANSWERS.get(k, "")).strip().lower().encode()).hexdigest() == v for k, v in KEY.items())
print(f"{score} of 5")
M.check(score >= 4, "entry level reached: see you on Day 1" if score >= 4 else "redo the exercises the missed questions name")
