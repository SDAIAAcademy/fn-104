# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=18"]
# ///
# %% [markdown]
# # Lab 4.1 · Three formats, measured
#
# Day 4 · Session 1 (Choosing a file format) · 25 min. The integration engineer must send the clean shipment table to a partner, keep
# a monthly archive and feed a dashboard. He asks which format for which. You write the same table as delimited
# text, JSON Lines and Parquet, measure size and read time, check which types survive the round trip, and write a
# recommendation per use.
#
# **AI-tutor.** An assistant may explain a format or a reader option; the measurements are yours.
#
# **Reference state.** `data/reference/clean_shipments.parquet` (16,987 shipments, the result of Lab 3.2).
#
# **Tasks**
# - [ ] 1 · Write the table three ways (5')
# - [ ] 2 · Size on disk (4')
# - [ ] 3 · Read time, best of several runs (6')
# - [ ] 4 · Which types survive the round trip (6')
# - [ ] 5 · A recommended format for each use (4')
# - [ ] ✱ Stretch · Compression codecs of the columnar file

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

import time
import pandas as pd
import courier as M

table = M.reference("clean_shipments")
OUT = M.lab_dir("D4_1")
print(table.dtypes)

# %% [markdown]
# ## 1 · Write the table three ways (5')
#
# ✏️ **Exercise** · Write `write_all(df)` returning a dict `{format: path}` for `csv` (`to_csv`, no index), `jsonl`
# (`to_json(orient="records", lines=True, date_format="iso")`) and `parquet` (`to_parquet`, no index).

# %%
def write_all(df: pd.DataFrame) -> dict:
    # BEGIN SOLUTION
    paths = {"csv": OUT / "shipments.csv", "jsonl": OUT / "shipments.jsonl", "parquet": OUT / "shipments.parquet"}
    df.to_csv(paths["csv"], index=False)
    df.to_json(paths["jsonl"], orient="records", lines=True, date_format="iso")
    df.to_parquet(paths["parquet"], index=False)
    return paths
    # END SOLUTION


# %%
try:
    paths = write_all(table)
except NotImplementedError:
    paths = {"csv": OUT / "shipments.csv", "jsonl": OUT / "shipments.jsonl", "parquet": OUT / "shipments.parquet"}
    table.to_csv(paths["csv"], index=False)
    table.to_json(paths["jsonl"], orient="records", lines=True, date_format="iso")
    table.to_parquet(paths["parquet"], index=False)
for k, p in paths.items():
    print(k, p.name)
print(paths["jsonl"].read_text(encoding="utf-8").splitlines()[0][:160])

# %% [markdown]
# ## 2 · Size on disk (4')
#
# ✏️ **Exercise** · Fill `sizes()`: kilobytes per format, one decimal.

# %%
def sizes() -> dict:
    # BEGIN SOLUTION
    return {k: round(p.stat().st_size / 1024, 1) for k, p in paths.items()}
    # END SOLUTION


# %%
try:
    kb = sizes()
except NotImplementedError:
    kb = {k: round(p.stat().st_size / 1024, 1) for k, p in paths.items()}
print(kb)
M.check(kb["parquet"] < kb["csv"] < kb["jsonl"], "Parquet is the smallest, JSON Lines the largest")

# %% [markdown]
# ## 3 · Read time, best of several runs (6')
#
# One run is noise. Take the best of several (`MX_QUICK=1` uses fewer). Use each library's plain reader.
#
# ✏️ **Exercise** · Write `best_of(fn, n)`: the fastest of `n` runs of `fn()`, in milliseconds.

# %%
READERS = {"csv": lambda: pd.read_csv(paths["csv"]),
           "jsonl": lambda: pd.read_json(paths["jsonl"], lines=True),
           "parquet": lambda: pd.read_parquet(paths["parquet"])}


def best_of(fn, n: int) -> float:
    # BEGIN SOLUTION
    times = []
    for _ in range(n):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return round(min(times) * 1000, 1)
    # END SOLUTION


# %%
N = M.pick(7, 3)
try:
    ms = {k: best_of(fn, N) for k, fn in READERS.items()}
except NotImplementedError:
    ms = {}
    for k, fn in READERS.items():
        t0 = time.perf_counter(); fn(); ms[k] = round((time.perf_counter() - t0) * 1000, 1)
print(f"best of {N}, milliseconds:", ms)
M.check(ms["parquet"] < ms["jsonl"], "Parquet reads faster than JSON Lines")

# %% [markdown]
# ## 4 · Which types survive the round trip (6')
#
# Read each file back with the plain reader and compare with the original: is each column's type the same, and
# are the values the same?
#
# ✏️ **Exercise** · Write `kept(back)`: for the five columns below, `True` when the column came back with the
# original's values (same text, same moment, same number, same missing values).

# %%
CHECK = ["phone", "created_at", "fee_sar", "cod_sar", "weight_missing"]


def kept(back: pd.DataFrame) -> dict:
    # BEGIN SOLUTION
    out = {}
    for c in CHECK:
        a, b = table[c], back[c]
        if c == "phone":
            out[c] = b.astype(str).equals(a.astype(str))
        elif c == "created_at":
            out[c] = pd.api.types.is_datetime64_any_dtype(b) and (pd.to_datetime(b) == a).all()
        elif c == "weight_missing":
            out[c] = b.dtype == bool and b.equals(a)
        else:
            out[c] = bool(((b.astype("Float64") - a).abs().fillna(0) < 0.005).all() and b.isna().sum() == a.isna().sum())
    return out
    # END SOLUTION


# %%
backs = {k: fn() for k, fn in READERS.items()}
try:
    types_kept = pd.DataFrame({k: kept(b) for k, b in backs.items()})
except NotImplementedError:
    types_kept = pd.DataFrame(M.reference("d4_1_types_kept"))
print(types_kept.to_string())
for k, b in backs.items():
    print(f"{k:8s} phone read as {b.phone.dtype}, created_at read as {b.created_at.dtype}")
M.check(types_kept["parquet"].all() and not types_kept.loc["phone", "csv"] and not types_kept.loc["created_at", "csv"],
        "Parquet keeps every type; CSV loses the phone's leading 0 and the timestamp type")

# %% [markdown]
# ## 5 · A recommended format for each use (4')
#
# ✏️ **Exercise** · Fill `recommend()`: one format and one reason for each use.

# %%
def recommend() -> dict:
    # BEGIN SOLUTION
    return {
        "send to a partner whose tools are unknown": ("csv, with a data dictionary that states every type",
                                                      "every tool reads it; the types travel in the dictionary"),
        "monthly archive and analysis": ("parquet", "smallest, fast to read a few columns, and the types are stored in the file"),
        "an event feed or an API log, one record at a time": ("jsonl", "each line is a complete record you can append"),
    }
    # END SOLUTION


# %%
try:
    rec = recommend()
except NotImplementedError:
    rec = {}
summary = pd.DataFrame({"kb": kb, "read_ms": ms, "types_kept": types_kept.sum().astype(int).astype(str) + " of 5"})
print(summary.to_string())
for use, (fmt, why) in rec.items():
    print(f"- {use}: {fmt} ({why})")
summary.to_csv(OUT / "format_comparison.csv")
M.check(len(rec) == 3, "a format for each of the three uses")

# %% [markdown]
# ## ✱ Stretch · Compression codecs

# %%
def codecs_table() -> pd.DataFrame:
    # BEGIN SOLUTION
    rows = []
    for codec in ["none", "snappy", "zstd", "gzip"]:
        p = OUT / f"shipments_{codec}.parquet"
        table.to_parquet(p, index=False, compression=None if codec == "none" else codec)
        rows.append((codec, round(p.stat().st_size / 1024, 1), best_of(lambda: pd.read_parquet(p), N)))
    return pd.DataFrame(rows, columns=["codec", "kb", "read_ms"])
    # END SOLUTION


try:
    print(codecs_table().to_string(index=False))
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. The CSV file read back has `phone` as a whole number. Is that a fault of the file or of the reader?
#    <details><summary>Answer</summary>Of neither alone: CSV stores no types, so the reader guesses. Send a data dictionary,
#    or read with declared types, as in Lab 3.1.</details>
# 2. Why is Parquet smaller than CSV for the same rows?
#    <details><summary>Answer</summary>It stores each column together, with an encoding and compression that suit it; a
#    column of eight hub codes compresses to almost nothing.</details>
# 3. When is JSON Lines the right choice?
#    <details><summary>Answer</summary>For records that arrive one at a time (events, logs, API responses), and for nested
#    fields; each line is valid on its own, so a file can be appended and read line by line.</details>
#
# **Carry forward.** `artifacts/D4_1/format_comparison.csv`: the LO6 evidence.
