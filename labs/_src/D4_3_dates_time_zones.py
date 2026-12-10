# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "duckdb>=1.4", "hijridate>=2.5", "tzdata>=2025.2"]
# ///
# %% [markdown]
# # Lab 4.3 · One calendar, one clock
#
# Day 4 · Session 3 (Dates and time zones) · 25 min. The legacy billing system dates invoices in the Hijri
# calendar (Umm al-Qura); the tracking app records delivery scans in UTC; the operations database keeps Riyadh local
# time. You convert all of them to one standard, quarantine the dates that cannot exist, and find the shipments
# whose delivery day changes with the conversion, and what that does to on-time delivery.
#
# **AI-tutor.** An assistant may explain a calendar or a time-zone function; the conversions are yours.
#
# **Reference state.** `data/raw/dates/billing_dates.csv` and `scan_events.csv` (3,000 delivered shipments), and
# `data/db/` through `M.db()`.
#
# **Tasks**
# - [ ] 1 · Convert the Hijri invoice dates (7')
# - [ ] 2 · Compare them with the shipment dates (4')
# - [ ] 3 · Convert UTC scans to Riyadh time (5')
# - [ ] 4 · Shipments whose day changed, and on-time delivery (9')
# - [ ] ✱ Stretch · Write every timestamp as ISO 8601 with its offset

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
    while not Path("mirsal.py").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

from datetime import date
import pandas as pd
from hijridate import Hijri, Gregorian
import mirsal as M

DATES = M.RAW / "dates"
bills = pd.read_csv(DATES / "billing_dates.csv", dtype=str)
scans = pd.read_csv(DATES / "scan_events.csv", dtype=str)
con = M.db()
ships = con.sql("SELECT shipment_id, created_at, promised_date, service FROM shipments").df()
REF = M.reference("d4_3")
print(bills.head(3).to_string(index=False))
print(scans.head(3).to_string(index=False))

# %% [markdown]
# ## 1 · Convert the Hijri invoice dates (7')
#
# The Umm al-Qura calendar is Saudi Arabia's official Hijri calendar; its month lengths (29 or 30 days) come from
# published tables, not from a formula. `hijridate` holds those tables:

# %%
print(Hijri(1448, 3, 15).to_gregorian(), "|", Gregorian(2026, 9, 1).to_hijri(), "|",
      "days in 1448/03:", Hijri(1448, 3, 1).month_length())

# %% [markdown]
# ✏️ **Exercise** · Write `to_gregorian(s)`: `"1448/03/15"` → a `date`, or `None` when the date cannot exist (the
# library raises `ValueError` for a 30th in a 29-day month).

# %%
def to_gregorian(s: str):
    # BEGIN SOLUTION
    y, m, d = (int(x) for x in s.split("/"))
    try:
        return Hijri(y, m, d).to_gregorian()
    except ValueError:
        return None
    # END SOLUTION


# %%
try:
    bills["invoice_date"] = bills.invoice_date_hijri.map(to_gregorian)
except NotImplementedError:
    def _g(s):
        y, m, d = (int(x) for x in s.split("/"))
        try:
            return Hijri(y, m, d).to_gregorian()
        except ValueError:
            return None
    bills["invoice_date"] = bills.invoice_date_hijri.map(_g)
bad = bills[bills.invoice_date.isna()]
print(bad.to_string(index=False))
M.check(len(bad) == REF["invalid_hijri"], f"{len(bad)} invoice dates cannot exist: quarantine them with that reason")
quarantine = bad.assign(reason="Hijri date does not exist in the Umm al-Qura calendar")

# %% [markdown]
# ## 2 · Compare them with the shipment dates (4')
#
# Billing invoices a shipment on the day it was created. Join and compare.
#
# ✏️ **Exercise** · Write `date_check(bills)`: the valid invoices joined to the shipments, with a column
# `same_day` (invoice date equals the creation date).

# %%
def date_check(b: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    j = b.dropna(subset=["invoice_date"]).merge(ships, on="shipment_id", how="left", validate="one_to_one")
    j["same_day"] = j.invoice_date == j.created_at.dt.date
    return j
    # END SOLUTION


# %%
try:
    chk = date_check(bills)
except NotImplementedError:
    chk = bills.dropna(subset=["invoice_date"]).merge(ships, on="shipment_id", how="left")
    chk["same_day"] = chk.invoice_date == chk.created_at.dt.date
M.check(bool(chk.same_day.all()), f"all {len(chk):,} valid Hijri dates convert to the shipment's creation day")

# %% [markdown]
# ## 3 · Convert UTC scans to Riyadh time (5')
#
# `event_time_utc` ends in `Z`: UTC. Riyadh is UTC+03:00 all year (no daylight saving). Use the time-zone database
# (`Asia/Riyadh`), never a hand-written +3: the database also knows the zones where the offset changes.
#
# ✏️ **Exercise** · Write `to_riyadh(s)`: parse the UTC text to an aware timestamp and convert it to `Asia/Riyadh`.

# %%
def to_riyadh(s: pd.Series) -> pd.Series:
    # BEGIN SOLUTION
    return pd.to_datetime(s, format="%Y-%m-%dT%H:%M:%SZ", utc=True).dt.tz_convert("Asia/Riyadh")
    # END SOLUTION


# %%
try:
    scans["riyadh"] = to_riyadh(scans.event_time_utc)
except NotImplementedError:
    scans["riyadh"] = pd.to_datetime(scans.event_time_utc, utc=True).dt.tz_convert("Asia/Riyadh")
local = pd.to_datetime(scans.warehouse_time_local, format="%Y-%m-%d %H:%M:%S")
print(scans[["event_time_utc", "riyadh", "warehouse_time_local"]].head(3).to_string(index=False))
M.check(bool((scans.riyadh.dt.tz_localize(None) == local).all()),
        "the converted scans equal the warehouse's local times: one clock")

# %% [markdown]
# 🔍 What would `pd.to_datetime(scans.warehouse_time_local).dt.tz_localize("UTC")` claim about those times? Why is a
# local time without an offset a problem when files are combined?

# %% [markdown]
# ## 4 · Shipments whose day changed, and on-time delivery (9')
#
# A report that takes the delivery **day** from the UTC text puts every delivery made in the first three hours after
# midnight, Riyadh time, on the day before.
#
# ✏️ **Exercise** · Write `day_changes()`: per shipment, the UTC date and the Riyadh date of the delivery scan, a flag
# `day_changed`, and `on_time_utc` and `on_time_riyadh` (delivered on or before `promised_date`; economy shipments
# have no promise and are left out).

# %%
def day_changes() -> pd.DataFrame:
    # BEGIN SOLUTION
    d = scans.assign(day_utc=pd.to_datetime(scans.event_time_utc, utc=True).dt.date, day_riyadh=scans.riyadh.dt.date)
    d["day_changed"] = d.day_utc != d.day_riyadh
    d = d.merge(ships, on="shipment_id", how="left", validate="one_to_one")
    d = d[d.promised_date.notna()].copy()
    promised = pd.to_datetime(d.promised_date).dt.date
    d["on_time_utc"] = d.day_utc <= promised
    d["on_time_riyadh"] = d.day_riyadh <= promised
    return d
    # END SOLUTION


# %%
try:
    dc = day_changes()
except NotImplementedError:
    dc = scans.assign(day_utc=pd.to_datetime(scans.event_time_utc, utc=True).dt.date, day_riyadh=scans.riyadh.dt.date)
    dc["day_changed"] = dc.day_utc != dc.day_riyadh
    dc = dc.merge(ships, on="shipment_id", how="left")
    dc = dc[dc.promised_date.notna()].copy()
    dc["on_time_utc"] = dc.day_utc <= pd.to_datetime(dc.promised_date).dt.date
    dc["on_time_riyadh"] = dc.day_riyadh <= pd.to_datetime(dc.promised_date).dt.date
changed = int(dc.day_changed.sum())
flips = dc[dc.on_time_utc != dc.on_time_riyadh]
print(f"{changed} of {len(dc):,} promised shipments change day; on-time by UTC day "
      f"{100 * dc.on_time_utc.mean():.1f}%, by Riyadh day {100 * dc.on_time_riyadh.mean():.1f}%")
print(flips[["shipment_id", "event_time_utc", "promised_date"]].head(5).to_string(index=False))
M.check(changed == REF["day_changed"] and len(flips) == REF["on_time_flips"],
        f"{changed} deliveries move to the previous day in UTC; {len(flips)} of them change on-time status")
quarantine[["shipment_id", "invoice_date_hijri", "reason"]].to_csv(M.lab_dir("D4_3") / "quarantine.csv", index=False)

# %% [markdown]
# ## ✱ Stretch · ISO 8601 with the offset
#
# Write the delivery times in ISO 8601 with their offset (the text ends in `+03:00`): anyone, anywhere, reads the
# same moment.

# %%
def iso_offset() -> pd.Series:
    # BEGIN SOLUTION
    return scans.riyadh.map(lambda t: t.isoformat())
    # END SOLUTION


try:
    print(iso_offset().head(3).to_string())
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Why convert Hijri dates with a library and not with "354 days a year"?
#    <details><summary>Answer</summary>Umm al-Qura month lengths come from the official tables, not a fixed rule; an
#    arithmetic calendar drifts by a day or more from the official one.</details>
# 2. A delivery an hour and a half after midnight, Riyadh time, on 5 October is stored as UTC. Which date does the
#    UTC text show?
#    <details><summary>Answer</summary>4 October, late in the evening. Take the day after converting to the business's
#    zone.</details>
# 3. Why use `Asia/Riyadh` instead of adding 3 hours?
#    <details><summary>Answer</summary>The zone name carries the rules; the same code then works for a zone with daylight
#    saving, and the stored value says which zone it is in.</details>
#
# **Carry forward.** `artifacts/D4_3/quarantine.csv`. The capstone's question 8 and 10 use the Riyadh delivery date.
