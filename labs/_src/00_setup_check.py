# %% [markdown]
# # Setup check
#
# Run this once before Day 1 (2 to 4 minutes). It installs the packages on Colab, generates the synthetic
# data of a parcel courier company (the case organisation), checks the package versions and runs a short smoke test of the tools the labs use. No model, no API key and
# no cloud account are needed.
#
# Locally: `cd labs && uv sync && uv run jupyter lab`. On Colab: run the cells; a CPU runtime is enough.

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
M.ensure_data()
print("data:", M.DATA.relative_to(M.LABS).as_posix(), "| quick mode:", M.QUICK)

# %% [markdown]
# ## 1 · Packages

# %%
import platform
from importlib.metadata import PackageNotFoundError, version

import pandas as pd

rows = []
for name in ["duckdb", "pandas", "polars", "pyarrow", "pandera", "hijridate", "tzdata"]:
    try:
        rows.append((name, version(name)))
    except PackageNotFoundError:
        rows.append((name, "MISSING"))
print("Python", platform.python_version(), "|", platform.system(), "| CPUs:", os.cpu_count())
M.check(all(v != "MISSING" for _, v in rows), "every package the labs use is installed")
pd.DataFrame(rows, columns=["package", "version"])

# %% [markdown]
# ## 2 · The courier company's data
#
# The data is synthetic, generated with a fixed seed by `courier_data.py`: no real customer, phone or address.

# %%
con = M.db()
counts = {t: M.scalar(con, f"SELECT count(*) FROM {t}") for t in M.TABLES}
M.check(counts["shipments"] == 16987 and counts["delivery_attempts"] == 20185,
        "the six tables load: 16,987 shipments and 20,185 delivery attempts")
pd.DataFrame(counts.items(), columns=["table", "rows"])

# %% [markdown]
# ## 3 · Smoke test: Arabic text, a time zone, Polars and Parquet

# %%
import polars as pl
from datetime import datetime
from zoneinfo import ZoneInfo
from hijridate import Hijri

name = M.scalar(con, "SELECT name_ar FROM hubs WHERE hub_id = 'H01'")
M.check(name.startswith("مركز"), f"Arabic text reads correctly: {name}")
M.check(datetime(2026, 8, 1, 21, tzinfo=ZoneInfo("UTC")).astimezone(ZoneInfo("Asia/Riyadh")).day == 2,
        "the time-zone database is installed")
M.check(str(Hijri(1448, 2, 18).to_gregorian()) == "2026-08-01", "the Umm al-Qura calendar converts")
p = M.lab_dir("00_setup") / "smoke.parquet"
pl.DataFrame({"hub": ["H01", "H02"], "shipments": [3, 2]}).write_parquet(p)
M.check(pl.read_parquet(p)["shipments"].sum() == 5, "Polars writes and reads Parquet")

# %% [markdown]
# ## You're ready
#
# If every check printed ✅, do the pre-work (`00_prework.ipynb`), then go to Lab 1.1 on Day 1. If a package is
# missing, run `uv sync` again (locally) or re-run the first cell (Colab). On Windows, see `labs/README.md` for long
# paths and for printing Arabic in a terminal.
