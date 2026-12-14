# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.4", "pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 1.2 · Ten filters where NULL decides
#
# Day 1 · Session 2 (Filters and NULL) · 25 min. Ten short filters on the shipments and attempts of a parcel courier company (the case organisation).
# For each one you write how many rows it returns **before** running it, using only the facts in step 1. Then you
# run them, score yourself, and rewrite three so that they mean what the operations team asked.
#
# **AI-off.** The predictions are the exercise: no assistant, and do not run the queries before you predict.
#
# **Reference state.** `data/db/` through `M.db()`, plus a five-line block list created in the setup cell.
#
# **Tasks**
# - [ ] 1 · Read the facts and the NULL profile (4')
# - [ ] 2 · Predict the row count of ten filters (8')
# - [ ] 3 · Run them and score your predictions (5')
# - [ ] 4 · Rewrite three filters so they answer the question (8')
# - [ ] ✱ Stretch · `count(*)`, `count(col)` and `count(DISTINCT col)` on one column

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
# The billing team's block list, kept by hand. Its last line was left empty.
con.execute("CREATE TABLE blocked (customer_id VARCHAR)")
con.execute("INSERT INTO blocked VALUES ('K00017'), ('K01250'), ('K02999'), ('K03804'), (NULL)")

# %% [markdown]
# ## 1 · Read the facts and the NULL profile (4')
#
# These are all the numbers you need. `failure_reason` is empty when an attempt succeeded; `cod_amount_sar` is
# empty for prepaid shipments; `promised_date` is empty for the economy service, which promises no date.

# %%
facts = {
    "attempts": "SELECT count(*) FROM delivery_attempts",
    "attempts failed": "SELECT count(*) FROM delivery_attempts WHERE outcome = 'failed'",
    "attempts refused": "SELECT count(*) FROM delivery_attempts WHERE outcome = 'failed' AND failure_reason = 'refused'",
    "shipments": "SELECT count(*) FROM shipments",
    "shipments cash on delivery": "SELECT count(*) FROM shipments WHERE payment = 'cod'",
    "prepaid with COD written as 0.00": "SELECT count(*) FROM shipments WHERE payment = 'prepaid' AND cod_amount_sar = 0",
    "shipments with no weight": "SELECT count(*) FROM shipments WHERE weight_kg IS NULL",
    "shipments of the 4 blocked customers": "SELECT count(*) FROM shipments WHERE customer_id IN ('K00017','K01250','K02999','K03804')",
}
for k, sql in facts.items():
    print(f"{k:40s} {M.scalar(con, sql):>7,}")
print(con.sql("SELECT * FROM blocked"))

# %% [markdown]
# ## 2 · Predict the row count of ten filters (8')
#
# ✏️ **Exercise** · Fill `predictions()` with one number per filter, and one line of reason for each in the cell
# after it. Use only the facts above.

# %%
FILTERS = {
    "F1": "SELECT count(*) FROM delivery_attempts WHERE failure_reason <> 'refused'",
    "F2": "SELECT count(*) FROM delivery_attempts WHERE failure_reason = NULL",
    "F3": "SELECT count(*) FROM delivery_attempts WHERE failure_reason IS NULL",
    "F4": "SELECT count(*) FROM delivery_attempts WHERE NOT (failure_reason = 'refused')",
    "F5": "SELECT count(*) FROM delivery_attempts WHERE failure_reason IS DISTINCT FROM 'refused'",
    "F6": "SELECT count(*) FROM shipments WHERE cod_amount_sar = 0",
    "F7": "SELECT count(*) FROM shipments WHERE cod_amount_sar IS NULL",
    "F8": "SELECT count(*) FROM shipments WHERE weight_kg > 5 OR weight_kg <= 5",
    "F9": "SELECT count(*) FROM shipments WHERE customer_id NOT IN (SELECT customer_id FROM blocked)",
    "F10": "SELECT count(*) FROM shipments WHERE customer_id NOT IN (SELECT customer_id FROM blocked WHERE customer_id IS NOT NULL)",
}
for k, sql in FILTERS.items():
    print(k, sql)


# %%
def predictions() -> dict:
    # BEGIN SOLUTION
    return {"F1": 3955 - 412, "F2": 0, "F3": 20185 - 3955, "F4": 3955 - 412, "F5": 20185 - 412,
            "F6": 199, "F7": 16987 - 6736 - 199, "F8": 16987 - 260, "F9": 0, "F10": 16987 - 17}
    # END SOLUTION


# %% [markdown]
# *Reasons* (one line each): F1 … F10.

# %% [markdown]
# ## 3 · Run them and score your predictions (5')

# %%
try:
    mine = predictions()
except NotImplementedError:
    mine = {}
    print("No predictions yet: the table below shows the actual counts only.")
actual = {k: M.scalar(con, sql) for k, sql in FILTERS.items()}
right = 0
for k in FILTERS:
    p = mine.get(k)
    ok = p == actual[k]
    right += ok
    print(f"{k:4s} predicted {str(p):>7s}  actual {actual[k]:>7,}  {'✅' if ok else '❌'}")
print(f"{right} of 10 right")
M.check(actual["F1"] == actual["F4"] and actual["F2"] == 0 and actual["F9"] == 0,
        "F1 and F4 drop every delivered attempt; '= NULL' and NOT IN over a NULL match nothing")

# %% [markdown]
# 🔍 F1 and F4 look like "every attempt that was not refused". Why do they return fewer than 20,000 rows?

# %% [markdown]
# ## 4 · Rewrite three filters so they answer the question (8')
#
# ✏️ **Exercise** · Write the three queries the team meant:
#
# - `not_refused()`: every attempt that was not refused, delivered ones included.
# - `not_blocked()`: shipments of customers who are not on the block list, whatever the empty line does.
# - `avg_cod()`: the average amount collected on cash-on-delivery shipments (the 199 prepaid zeros are not COD).

# %%
def not_refused() -> str:
    # BEGIN SOLUTION
    return "SELECT count(*) FROM delivery_attempts WHERE coalesce(failure_reason, '') <> 'refused'"
    # END SOLUTION


def not_blocked() -> str:
    # BEGIN SOLUTION
    return """SELECT count(*) FROM shipments s
              WHERE NOT EXISTS (SELECT 1 FROM blocked b WHERE b.customer_id = s.customer_id)"""
    # END SOLUTION


def avg_cod() -> str:
    # BEGIN SOLUTION
    return "SELECT round(avg(cod_amount_sar), 2) FROM shipments WHERE payment = 'cod'"
    # END SOLUTION


# %%
ref = M.reference("d1_2_fixed")
for name, fn in [("not_refused", not_refused), ("not_blocked", not_blocked), ("avg_cod", avg_cod)]:
    try:
        value = float(M.scalar(con, fn()))
    except NotImplementedError:
        value = ref[name]
    M.check(abs(value - ref[name]) < 0.01, f"{name}: {value:,.2f} (expected {ref[name]:,.2f})")
naive_avg = float(M.scalar(con, "SELECT round(avg(cod_amount_sar), 2) FROM shipments"))
print(f"avg(cod_amount_sar) over every row: {naive_avg:,.2f}, pulled down by the prepaid zeros")

# %% [markdown]
# ## ✱ Stretch · Three counts of one column

# %%
def three_counts() -> tuple:
    # BEGIN SOLUTION
    return con.execute("""SELECT count(*), count(failure_reason), count(DISTINCT failure_reason)
                          FROM delivery_attempts""").fetchall()[0]
    # END SOLUTION


try:
    print("count(*), count(failure_reason), count(DISTINCT failure_reason):", three_counts())
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. `WHERE failure_reason <> 'refused'` drops the delivered attempts. Why?
#    <details><summary>Answer</summary>For a delivered attempt the reason is NULL, so the comparison is UNKNOWN, not
#    TRUE, and WHERE keeps only TRUE rows.</details>
# 2. Why does `NOT IN (SELECT …)` return nothing when the list holds one NULL?
#    <details><summary>Answer</summary>`x NOT IN (a, b, NULL)` means `x <> a AND x <> b AND x <> NULL`; the last part is
#    UNKNOWN, so the whole condition is never TRUE. `NOT EXISTS` does not have this trap.</details>
# 3. Prepaid shipments carry NULL in 10,052 rows and 0.00 in 199. What should the cleaning log say?
#    <details><summary>Answer</summary>That two spellings of "no COD" exist, how many rows each has, and which one the
#    analysis keeps (NULL), so that averages over COD shipments are not pulled down.</details>
#
# **Carry forward.** Nothing: Lab 1.3 starts again from `M.db()`.
