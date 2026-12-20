# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=18", "polars>=1.30"]
# ///
# %% [markdown]
# # Lab 3.1 · Typed from the start
#
# Day 3 · Session 1 (Loading and typing) · 25 min. The dispatch system exports one CSV a month. You have three of
# them. You read one with the library's defaults and list what it got wrong, then load all three with explicit
# types, parse the day-first dates and the formatted numbers, and write down each type decision and its reason.
#
# **AI-tutor.** An assistant may explain an error or a function; it does not write your load.
#
# **Reference state.** `data/raw/exports/shipments_2026-08.csv`, `-09.csv`, `-10.csv`, exactly as exported.
#
# **Tasks**
# - [ ] 1 · Read one export with the defaults and list what went wrong (5')
# - [ ] 2 · Declare the types of every column (7')
# - [ ] 3 · Parse the dates and the numbers (8')
# - [ ] 4 · Write the type log (5')
# - [ ] ✱ Stretch · The same load in Polars with a declared schema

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
EXPORTS = sorted((M.RAW / "exports").glob("shipments_*.csv"))
print([p.name for p in EXPORTS])

# %% [markdown]
# ## 1 · Read one export with the defaults and list what went wrong (5')

# %%
naive = pd.read_csv(EXPORTS[0])
print(naive.dtypes)
print(naive.head(3).to_string())

# %% [markdown]
# Compare the frame with the first lines of the file itself:

# %%
print("".join(EXPORTS[0].open(encoding="utf-8").readlines()[:3]))

# %% [markdown]
# ✏️ **Exercise** · Fill `what_went_wrong()`: for each column the defaults got wrong, one line on what happened.

# %%
def what_went_wrong() -> dict:
    # BEGIN SOLUTION
    return {
        "Customer Phone": "read as a whole number: the leading 0 of every mobile number is gone",
        "Created": "left as text; read as a date without a format it would be taken month first",
        "Weight (kg)": "read as a number: 'n/a' and empty silently became missing, and '-1' stayed as if it were a weight",
        "Fee (SAR)": "text, because large fees are written with a thousands separator ('1,548.07')",
        "Updated At": "left as text",
    }
    # END SOLUTION


# %%
try:
    wrong = what_went_wrong()
except NotImplementedError:
    wrong = {}
for k, v in wrong.items():
    print(f"{k:16s} {v}")
print("phone as read:", naive["Customer Phone"].iloc[0], "| in the file: 0" + str(naive["Customer Phone"].iloc[0]))
M.check({"Customer Phone", "Created", "Fee (SAR)", "Weight (kg)"} <= set(wrong),
        "the four costly ones are listed: phone, created date, weight, fee")

# %% [markdown]
# ## 2 · Declare the types of every column (7')
#
# Read **every column as text first** (`dtype=str, keep_default_na=False`): nothing is guessed and nothing is lost.
# Then build the typed frame column by column, with nullable types (`string`, `Float64`) so that a missing value
# stays missing.
#
# ✏️ **Exercise** · Fill `TYPES`: the target type of each output column, as pandas names it.

# %%
def types() -> dict:
    # BEGIN SOLUTION
    return {"shipment_id": "string", "created_at": "datetime64", "customer_id": "string", "phone": "string",
            "hub_id": "string", "route_id": "string", "service": "string", "weight_kg": "Float64",
            "fee_sar": "Float64", "cod_sar": "Float64", "status_raw": "string", "updated_at": "datetime64"}
    # END SOLUTION


# %%
try:
    TYPES = types()
except NotImplementedError:
    TYPES = {"shipment_id": "string", "created_at": "datetime64", "customer_id": "string", "phone": "string",
             "hub_id": "string", "route_id": "string", "service": "string", "weight_kg": "Float64",
             "fee_sar": "Float64", "cod_sar": "Float64", "status_raw": "string", "updated_at": "datetime64"}
M.check(TYPES["phone"] == "string" and TYPES["shipment_id"] == "string", "identifiers and phone numbers are text")

# %% [markdown]
# ## 3 · Parse the dates and the numbers (8')
#
# - `Created` is day first: `pd.to_datetime(..., format="%d/%m/%Y %H:%M")`. A format never guesses.
# - `Fee (SAR)`: remove the thousands separator, then `pd.to_numeric`.
# - `Weight (kg)`: empty, `n/a` and `-1` all mean "unknown": make them missing, then numeric.
# - `COD (SAR)`: empty means no cash on delivery: missing. `Hub`: empty is missing (Lab 3.2 treats it).
#
# ✏️ **Exercise** · Write `load_month(path)` returning the typed frame with the columns of `TYPES` and a
# `source_file` column, then load all three months.

# %%
def load_month(path: Path) -> pd.DataFrame:
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    # BEGIN SOLUTION
    missing = {"": None, "n/a": None, "-1": None}
    return pd.DataFrame({
        "shipment_id": raw["Shipment No"].astype("string"),
        "created_at": pd.to_datetime(raw["Created"], format="%d/%m/%Y %H:%M"),
        "customer_id": raw["Customer ID"].astype("string"),
        "phone": raw["Customer Phone"].astype("string"),
        "hub_id": raw["Hub"].replace("", None).astype("string"),
        "route_id": raw["Route"].astype("string"),
        "service": raw["Service"].astype("string"),
        "weight_kg": pd.to_numeric(raw["Weight (kg)"].replace(missing)).astype("Float64"),
        "fee_sar": pd.to_numeric(raw["Fee (SAR)"].str.replace(",", "", regex=False)).astype("Float64"),
        "cod_sar": pd.to_numeric(raw["COD (SAR)"].replace("", None)).astype("Float64"),
        "status_raw": raw["Status"].astype("string"),
        "updated_at": pd.to_datetime(raw["Updated At"], format="%Y-%m-%d %H:%M:%S"),
        "source_file": path.name,
    })
    # END SOLUTION


# %%
try:
    typed = pd.concat([load_month(p) for p in EXPORTS], ignore_index=True)
except NotImplementedError:
    typed = M.reference("typed_exports")
ref = M.reference("typed_exports")
print(typed.dtypes)
M.check(len(typed) == len(ref) == 17615, f"{len(typed):,} rows from three files")
M.check(typed.phone.str.startswith("05").all(), "every phone number keeps its leading 0")
M.check(typed.created_at.dt.month.isin([8, 9, 10, 11]).all() and typed.created_at.dt.day.max() == 31,
        "dates read day first: no 31st of a month read as a month")
M.check(abs(float(typed.fee_sar.sum()) - float(ref.fee_sar.sum())) < 0.01, f"fees parsed: {float(typed.fee_sar.sum()):,.2f} SAR")
print("weights unknown:", int(typed.weight_kg.isna().sum()), "| hubs empty:", int(typed.hub_id.isna().sum()))

# %% [markdown]
# 🔍 What would `pd.to_datetime("03/08/2026")` return without a format? Try it. Which month is that?

# %% [markdown]
# ## 4 · Write the type log (5')
#
# One line per column: the raw form, the type you chose, and why. This log goes into the capstone's data dictionary.
#
# ✏️ **Exercise** · Fill `type_log()` for at least the six columns whose decision was not obvious.

# %%
def type_log() -> list[tuple[str, str, str, str]]:
    # BEGIN SOLUTION
    return [
        ("phone", "0598234327", "string", "an identifier, not a quantity; a number type drops the leading 0"),
        ("customer_id", "K01392", "string", "an identifier; never summed"),
        ("created_at", "01/08/2026 12:56", "datetime64, format %d/%m/%Y %H:%M", "day first; a guess reads it month first"),
        ("weight_kg", "n/a, -1, empty", "Float64 with missing values", "three spellings of unknown; -1 is not a weight"),
        ("fee_sar", '"1,548.07"', "Float64", "thousands separator removed before parsing"),
        ("cod_sar", "empty", "Float64 with missing values", "empty means no cash on delivery, not 0"),
        ("hub_id", "empty", "string with missing values", "left missing here; Lab 3.2 derives it from the route"),
    ]
    # END SOLUTION


# %%
try:
    log = pd.DataFrame(type_log(), columns=["column", "raw", "type", "reason"])
except NotImplementedError:
    log = pd.DataFrame(columns=["column", "raw", "type", "reason"])
print(log.to_string(index=False))
out = M.lab_dir("D3_1")
log.to_csv(out / "type_log.csv", index=False)
typed.to_parquet(out / "typed_exports.parquet", index=False)
M.check(len(log) >= 6, f"{len(log)} type decisions logged; the typed table is saved for Lab 3.2")

# %% [markdown]
# ## ✱ Stretch · The same load in Polars
#
# Polars takes a declared schema at read time. Read the August file with every column as text, then cast.

# %%
def polars_load():
    # BEGIN SOLUTION
    import polars as pl
    df = pl.read_csv(EXPORTS[0], infer_schema=False)
    return df.select(
        pl.col("Shipment No").alias("shipment_id"),
        pl.col("Created").str.strptime(pl.Datetime, "%d/%m/%Y %H:%M").alias("created_at"),
        pl.col("Customer Phone").alias("phone"),
        pl.col("Fee (SAR)").str.replace_all(",", "").cast(pl.Float64).alias("fee_sar"),
        pl.when(pl.col("Weight (kg)").is_in(["", "n/a", "-1"])).then(None)
          .otherwise(pl.col("Weight (kg)")).cast(pl.Float64).alias("weight_kg"),
    )
    # END SOLUTION


try:
    print(polars_load().head(3))
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Why read every column as text first?
#    <details><summary>Answer</summary>Nothing is guessed or lost on the way in; each conversion is then a stated
#    decision you can log, test and repeat.</details>
# 2. A mobile number is all digits. Why is it not a number?
#    <details><summary>Answer</summary>Nobody adds or averages phone numbers; as a number it loses its leading 0 and any
#    + or spaces.</details>
# 3. What is wrong with replacing `n/a` weights by 0?
#    <details><summary>Answer</summary>It invents a weight and pulls every average down; missing stays missing, and the
#    log says how many.</details>
#
# **Carry forward.** `artifacts/D3_1/typed_exports.parquet` and `type_log.csv`. Lab 3.2 starts from the supplied
# copy, `data/reference/typed_exports.parquet`, if yours is missing.
