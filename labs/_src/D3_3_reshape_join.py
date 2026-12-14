# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=18", "polars>=1.30"]
# ///
# %% [markdown]
# # Lab 3.3 · From a wide sheet to a checked join
#
# Day 3 · Session 3 (Reshape and join) · 25 min. The hub performance lead keeps a sheet by hand: one row per hub, three columns per
# month (volume, on-time percentage, complaints). The head of network operations wants it next to the system's own monthly volumes. You
# reshape the sheet into tidy form, map its hub names to hub ids, and join it to the system with checks that stop
# a join from silently losing or adding rows.
#
# **AI-tutor.** An assistant may explain melt, pivot or merge; it does not write your join.
#
# **Reference state.** `data/raw/hub_kpis_wide.csv` (the sheet) and `data/reference/clean_shipments.parquet` (the
# clean shipments of Lab 3.2).
#
# **Tasks**
# - [ ] 1 · Melt the wide sheet to long form (6')
# - [ ] 2 · Map the sheet's hub names to hub ids (6')
# - [ ] 3 · Pivot to one row per hub and month (5')
# - [ ] 4 · Join with the system volumes and check the counts (8')
# - [ ] ✱ Stretch · The same reshape in Polars with unpivot and pivot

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

wide = pd.read_csv(M.RAW / "hub_kpis_wide.csv", dtype={"Hub": "string"})
clean = M.reference("clean_shipments")
hubs = M.db().sql("SELECT hub_id, name_en FROM hubs").df()
print(wide.to_string(index=False))

# %% [markdown]
# ## 1 · Melt the wide sheet to long form (6')
#
# Tidy data has one row per observation. Here an observation is one indicator, for one hub, in one month. The
# column names hold two variables (month and indicator), so melt first, then split the name.
#
# ✏️ **Exercise** · Write `to_long(wide)` with columns `hub_name`, `month`, `indicator`, `value` (a number).

# %%
def to_long(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    long = df.melt(id_vars="Hub", var_name="column", value_name="value").rename(columns={"Hub": "hub_name"})
    parts = long["column"].str.split(" ", n=1, expand=True)
    long["month"], long["indicator"] = parts[0], parts[1]
    long["value"] = pd.to_numeric(long["value"])
    return long[["hub_name", "month", "indicator", "value"]]
    # END SOLUTION


# %%
try:
    long = to_long(wide)
except NotImplementedError:
    long = wide.melt(id_vars="Hub", var_name="column", value_name="value").rename(columns={"Hub": "hub_name"})
    long[["month", "indicator"]] = long["column"].str.split(" ", n=1, expand=True)
    long["value"] = pd.to_numeric(long["value"])
    long = long[["hub_name", "month", "indicator", "value"]]
print(long.head(6).to_string(index=False))
M.check(len(long) == 8 * 3 * 3, f"{len(long)} rows: 8 hubs, 3 months, 3 indicators")

# %% [markdown]
# ## 2 · Map the sheet's hub names to hub ids (6')
#
# First try the obvious join on the name, and count what matches.

# %%
naive = long.merge(hubs, left_on="hub_name", right_on="name_en", how="left", indicator=True)
print(naive.drop_duplicates("hub_name")[["hub_name", "name_en", "_merge"]].to_string(index=False))

# %% [markdown]
# ✏️ **Exercise** · Write `name_key(s)`: a key that makes "City C5-South" and "City C3  South" equal to the system's
# names (lower case, hyphens as spaces, runs of spaces as one). Map every sheet name to a `hub_id`.

# %%
def name_key(s: pd.Series) -> pd.Series:
    # BEGIN SOLUTION
    return s.str.lower().str.replace("-", " ", regex=False).str.split().str.join(" ")
    # END SOLUTION


# %%
try:
    key_sheet, key_hubs = name_key(long.hub_name), name_key(hubs.name_en)
except NotImplementedError:
    norm = lambda s: s.str.lower().str.replace("-", " ", regex=False).str.split().str.join(" ")
    key_sheet, key_hubs = norm(long.hub_name), norm(hubs.name_en)
mapping = dict(zip(key_hubs, hubs.hub_id))
long["hub_id"] = key_sheet.map(mapping)
print(long.drop_duplicates("hub_name")[["hub_name", "hub_id"]].to_string(index=False))
M.check(long.hub_id.notna().all(), "all eight sheet names map to a hub id")

# %% [markdown]
# ## 3 · Pivot to one row per hub and month (5')
#
# ✏️ **Exercise** · Write `to_hub_month(long)`: one row per `hub_id` and `month`, one column per indicator.

# %%
def to_hub_month(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    t = df.pivot(index=["hub_id", "month"], columns="indicator", values="value").reset_index()
    t.columns.name = None
    return t.rename(columns={"volume": "sheet_volume", "on-time %": "on_time_pct"})
    # END SOLUTION


# %%
try:
    sheet = to_hub_month(long)
except NotImplementedError:
    sheet = long.pivot(index=["hub_id", "month"], columns="indicator", values="value").reset_index()
    sheet.columns.name = None
    sheet = sheet.rename(columns={"volume": "sheet_volume", "on-time %": "on_time_pct"})
print(sheet.head(4).to_string(index=False))
M.check(len(sheet) == 24 and not sheet.duplicated(["hub_id", "month"]).any(), "24 rows, one per hub and month")

# %% [markdown]
# ## 4 · Join with the system volumes and check the counts (8')
#
# The system volume is the number of shipments that were not cancelled, per destination hub and month of creation.
#
# ✏️ **Exercise** · Write `checked_join(sheet, system)`: an outer merge on `hub_id` and `month` with
# `validate="one_to_one"` and `indicator=True`; assert that every row matched and that the row count did not change.
# Then add `gap = sheet_volume - system_volume`.

# %%
system = (clean[clean.status != "cancelled"].assign(month=clean.created_at.dt.strftime("%Y-%m"))
          .groupby(["hub_id", "month"]).size().rename("system_volume").reset_index())


def checked_join(sheet: pd.DataFrame, system: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    j = sheet.merge(system, on=["hub_id", "month"], how="outer", validate="one_to_one", indicator=True)
    assert (j["_merge"] == "both").all(), j[j["_merge"] != "both"]
    assert len(j) == len(sheet) == len(system)
    j["gap"] = j.sheet_volume - j.system_volume
    return j.drop(columns="_merge")
    # END SOLUTION


# %%
try:
    joined = checked_join(sheet, system)
except NotImplementedError:
    joined = sheet.merge(system, on=["hub_id", "month"], how="outer", validate="one_to_one")
    joined["gap"] = joined.sheet_volume - joined.system_volume
print(joined[["hub_id", "month", "sheet_volume", "system_volume", "gap"]].to_string(index=False))
off = joined[joined.gap != 0]
M.check(len(off) == 1 and off.iloc[0].hub_id == "H05" and off.iloc[0].month == "2026-09" and off.iloc[0].gap == 100,
        "one hand-typed volume disagrees with the system: City C2, September, 100 too many")
joined.to_csv(M.lab_dir("D3_3") / "hub_month.csv", index=False)

# %% [markdown]
# 🔍 What would `validate="one_to_one"` have said if the sheet had kept "City C5-South" and "City C5 South" as two
# rows mapping to the same hub?

# %% [markdown]
# ## ✱ Stretch · The same reshape in Polars

# %%
def polars_reshape():
    # BEGIN SOLUTION
    import polars as pl
    w = pl.read_csv(M.RAW / "hub_kpis_wide.csv")
    long_pl = (w.unpivot(index="Hub", variable_name="column", value_name="value")
                .with_columns(pl.col("column").str.split_exact(" ", 1).struct.rename_fields(["month", "indicator"]))
                .unnest("column"))
    return long_pl.pivot(on="indicator", index=["Hub", "month"], values="value")
    # END SOLUTION


try:
    print(polars_reshape().head(4))
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. The sheet's column "2026-09 volume" holds two variables. Which?
#    <details><summary>Answer</summary>The month and the indicator. Tidy data puts each variable in its own column.</details>
# 2. Why does an outer join with an indicator catch more than an inner join?
#    <details><summary>Answer</summary>An inner join drops unmatched rows without a word; the outer join keeps them and the
#    indicator says which side they came from.</details>
# 3. What does `validate="one_to_one"` protect against?
#    <details><summary>Answer</summary>A key repeated on either side, which would multiply rows: the fan-out of Day 1, in a
#    dataframe.</details>
#
# **Carry forward.** `artifacts/D3_3/hub_month.csv`. Tell the hub performance lead about City C2's September volume.
