# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.4", "pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 1.1 · The grain sheet
#
# Day 1 · Session 1 (Grain, keys and cardinality) · 25 min. The head of network operations at
# a parcel courier company (the case organisation) wants twenty questions answered from the operations database. Before any of them, you write
# down what one row of each of the six tables means (its **grain**) and prove it with counting queries.
#
# **AI-off.** Grain and predictions are your own reasoning: no assistant in this lab.
#
# **Reference state.** `data/db/` (six tables exported each night), loaded by `M.db()` into a fresh in-memory DuckDB.
#
# **Tasks**
# - [ ] 1 · Look at the six tables (4')
# - [ ] 2 · Write the grain and the key of each table (6')
# - [ ] 3 · Confirm each key by counting (8')
# - [ ] 4 · Check the foreign keys for orphans (7')
# - [ ] ✱ Stretch · A minimal customer view for analysts, labelled with its classification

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
# ## 1 · Look at the six tables (4')
#
# Count the rows of each table and read the columns. Do not decide anything yet.

# %%
for t in M.TABLES:
    print(f"{t:18s} {M.scalar(con, f'SELECT count(*) FROM {t}'):>7,} rows")
print(con.sql("DESCRIBE couriers"))
print(con.sql("SELECT * FROM couriers ORDER BY courier_id LIMIT 5"))

# %% [markdown]
# ## 2 · Write the grain and the key of each table (6')
#
# The grain is a sentence: "one row per …". The key is the column, or the columns, that the sentence names.
#
# ✏️ **Exercise** · Fill `grain_sheet()`: for each table, the sentence and the list of key columns. Write what you
# *believe* first; step 3 tests it.

# %%
def grain_sheet() -> dict:
    # BEGIN SOLUTION
    return {
        "hubs": ("one row per hub", ["hub_id"]),
        "routes": ("one row per delivery route of a hub", ["route_id"]),
        "couriers": ("one row per courier per stint at a hub", ["courier_id", "valid_from"]),
        "customers": ("one row per customer", ["customer_id"]),
        "shipments": ("one row per shipment", ["shipment_id"]),
        "delivery_attempts": ("one row per delivery attempt", ["attempt_id"]),
    }
    # END SOLUTION


# %%
try:
    sheet = grain_sheet()
except NotImplementedError:
    sheet = {t: (g, k) for t, (g, k) in M.reference("grain_sheet").items()}
for t, (g, k) in sheet.items():
    print(f"{t:18s} {g:45s} key: {', '.join(k)}")
M.check(set(sheet) == set(M.TABLES), "a grain for each of the six tables")

# %% [markdown]
# ## 3 · Confirm each key by counting (8')
#
# A key is unique when the number of rows equals the number of distinct key values, and no key value is NULL.
#
# ✏️ **Exercise** · Write `key_counts(table, cols)` returning `(rows, distinct_keys, null_keys)`. Then run it on
# every table of your sheet. If a key fails, look at the rows that share a value and correct the grain above.

# %%
def key_counts(table: str, cols: list[str]) -> tuple[int, int, int]:
    # BEGIN SOLUTION
    key = ", ".join(cols)
    nulls = " OR ".join(f"{c} IS NULL" for c in cols)
    return con.execute(f"""SELECT count(*), count(DISTINCT ({key})), count(*) FILTER (WHERE {nulls})
                           FROM {table}""").fetchall()[0]
    # END SOLUTION


# %%
results = {}
for t, (g, cols) in sheet.items():
    try:
        rows, distinct, nulls = key_counts(t, cols)
    except NotImplementedError:
        rows, distinct, nulls = M.reference("key_counts")[t]
    results[t] = (rows, distinct, nulls)
    print(f"{t:18s} rows {rows:>7,}  distinct keys {distinct:>7,}  null keys {nulls}  "
          f"{'unique' if rows == distinct and nulls == 0 else 'NOT UNIQUE'}")
naive = M.scalar(con, "SELECT count(DISTINCT courier_id) FROM couriers")
M.check(naive == 96 and results["couriers"][0] == 102, "couriers holds 102 rows for 96 couriers: courier_id alone is not the key")
M.check(all(r == d and n == 0 for r, d, n in results.values()), "every key in your sheet is unique and never NULL")

# %% [markdown]
# 🔍 Look at the couriers who appear twice. What happened to them, and on which date?

# %%
print(con.sql("""SELECT * FROM couriers WHERE courier_id IN
                 (SELECT courier_id FROM couriers GROUP BY courier_id HAVING count(*) > 1)
                 ORDER BY courier_id, valid_from"""))

# %% [markdown]
# ## 4 · Check the foreign keys for orphans (7')
#
# A foreign key points at the key of another table. An **orphan** is a value with nothing to point at.
#
# ✏️ **Exercise** · Write `orphans(child, col, parent, pcol)`: the number of child rows whose `col` has no match in
# `parent.pcol` (an anti join). Run it on the five links below.

# %%
def orphans(child: str, col: str, parent: str, pcol: str) -> int:
    # BEGIN SOLUTION
    return M.scalar(con, f"""SELECT count(*) FROM {child} c
                             WHERE c.{col} IS NOT NULL
                               AND NOT EXISTS (SELECT 1 FROM {parent} p WHERE p.{pcol} = c.{col})""")
    # END SOLUTION


# %%
links = [("shipments", "customer_id", "customers", "customer_id"), ("shipments", "dest_hub", "hubs", "hub_id"),
         ("shipments", "route_id", "routes", "route_id"), ("delivery_attempts", "shipment_id", "shipments", "shipment_id"),
         ("delivery_attempts", "courier_id", "couriers", "courier_id")]
try:
    found = {f"{c}.{k} -> {p}": orphans(c, k, p, pk) for c, k, p, pk in links}
except NotImplementedError:
    found = M.reference("orphans")
for link, n in found.items():
    print(f"{link:50s} orphans: {n}")
M.check(all(n == 0 for n in found.values()), "no orphans: every link finds its parent")

# %% [markdown]
# Save your grain sheet: the evidence of outcome LO1 starts here.

# %%
import pandas as pd
out = M.lab_dir("D1_1") / "grain_sheet.csv"
pd.DataFrame([(t, g, " + ".join(k), *results[t]) for t, (g, k) in sheet.items()],
             columns=["table", "grain", "key", "rows", "distinct_keys", "null_keys"]).to_csv(out, index=False)
print("saved", out.relative_to(M.LABS))

# %% [markdown]
# ## ✱ Stretch · A minimal customer view
#
# An analyst who counts deliveries by district needs neither the name nor the phone. Create a view with only what
# the analysis needs, and label both the table and the view with an NDMO classification level.

# %%
def minimal_view() -> dict:
    # BEGIN SOLUTION
    con.execute("CREATE OR REPLACE VIEW customers_analyst AS SELECT customer_id, city, district_ar FROM customers")
    print(con.sql("SELECT * FROM customers_analyst LIMIT 3"))
    return {"customers": "Restricted: names, phones and addresses are personal data",
            "customers_analyst": "Restricted: still linkable through customer_id until the id is pseudonymised"}
    # END SOLUTION


try:
    print(minimal_view())
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. A table is called `couriers`. Why is "one row per courier" a guess and not a fact?
#    <details><summary>Answer</summary>A name says what a table is about, not what one row means. Only counting
#    proves it: 102 rows for 96 couriers here, because a courier who moves hub gets a new stint.</details>
# 2. `count(*)` equals `count(DISTINCT key)`. What else must you check before calling it a key?
#    <details><summary>Answer</summary>That no key value is NULL: `count(DISTINCT …)` ignores NULLs, so a NULL key
#    can hide.</details>
# 3. What does the couriers grain do to a join from attempts to couriers on `courier_id`?
#    <details><summary>Answer</summary>It repeats every attempt of a courier who moved: two stints, two matches.
#    Lab 1.3 measures it.</details>
#
# **Carry forward.** `artifacts/D1_1/grain_sheet.csv`. Every later lab starts again from `M.db()`.
