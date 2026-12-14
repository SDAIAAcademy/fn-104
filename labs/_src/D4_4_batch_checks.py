# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pandera>=0.24", "duckdb>=1.4"]
# ///
# %% [markdown]
# # Lab 4.4 · The batch that does not load
#
# Day 4 · Session 4 (Checks that stop a bad batch) · 25 min. Every morning the dispatch system drops a daily file
# that the integration engineer loads into the operations database. Three files have arrived. You declare what a good batch looks like,
# run the declaration on each file, report every rule that fails, quarantine the rows that fail with their reason,
# and reject the batch whose structure is wrong.
#
# **AI-tutor.** An assistant may explain the validation library; the rules and the decisions are yours.
#
# **Reference state.** `data/raw/daily/shipments_2026-11-01.csv`, `-11-02.csv`, `-11-03.csv`; the hubs through
# `M.db()`.
#
# **Tasks**
# - [ ] 1 · Declare the schema (8')
# - [ ] 2 · Run it on the good file (3')
# - [ ] 3 · Run it on the defective file and report each rule (6')
# - [ ] 4 · Quarantine rows or reject the batch (8')
# - [ ] ✱ Stretch · The same rules as plain assertions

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
import pandera.pandas as pa
from pandera.errors import SchemaErrors
import courier as M

DAILY = M.RAW / "daily"
HUBS = sorted(r[0] for r in M.rows(M.db(), "SELECT hub_id FROM hubs"))
COLUMNS = ["shipment_id", "customer_id", "dest_hub", "route_id", "created_at", "service", "promised_date",
           "weight_kg", "fee_sar", "payment", "cod_amount_sar", "status"]
PLANTED = M.reference("planted")["daily_defects"]


def read_batch(name: str) -> pd.DataFrame:
    """Every column as text: a reader that guesses types would hide the faults."""
    return pd.read_csv(DAILY / name, dtype=str, keep_default_na=False)


def parse(raw: pd.DataFrame):
    """Text to types. A value that is present but does not parse becomes a failure with its rule, not a silent NaN."""
    df = raw.copy()
    fails = []
    for col, kind in [("created_at", "ts"), ("promised_date", "date"), ("weight_kg", "num"), ("fee_sar", "num"),
                      ("cod_amount_sar", "num")]:
        if col not in df:
            continue
        txt = df[col].replace("", None)
        if kind == "num":
            val = pd.to_numeric(txt, errors="coerce")
        else:
            val = pd.to_datetime(txt, format="%Y-%m-%d %H:%M:%S" if kind == "ts" else "%Y-%m-%d", errors="coerce")
        bad = txt.notna() & val.isna()
        rule = f"{col} not a {'number' if kind == 'num' else 'date'}"
        fails += [(rule, i) for i in df.index[bad]]
        df[col] = val
    return df, pd.DataFrame(fails, columns=["rule", "row"])


raw1 = read_batch("shipments_2026-11-01.csv")
print(raw1.head(3).to_string(index=False))

# %% [markdown]
# ## 1 · Declare the schema (8')
#
# A schema states what a good batch is, so a program can say no. Rules of five kinds, each named by its failure so
# the report reads as a list of faults:
#
# | Kind | Rules here |
# |---|---|
# | structure | exactly the twelve columns (`strict=True`) |
# | type | numbers, dates and timestamps parse (done by `parse`, above) |
# | range | weight above 0 and at most 70 kg; fee above 0; created within the batch day; promised not before created |
# | set | service, payment and status from fixed lists; destination hub a known hub |
# | key | `shipment_id` in the form MX + ten digits, and not repeated |
#
# ✏️ **Exercise** · Write `make_schema(day)` with `pa.DataFrameSchema`, `pa.Column` and `pa.Check`. Give each check a
# `name` (and, for the built-in checks such as `pa.Check.le`, the same text as `error`, which is what the report
# shows): `"weight_kg above 70"`, `"created_at outside the batch day"`, `"dest_hub not a known hub"`,
# `"status not in the allowed set"`, `"promised_date before created_at"`, `"shipment_id repeated"`, and so on.

# %%
def make_schema(day: str) -> pa.DataFrameSchema:
    start, end = pd.Timestamp(day), pd.Timestamp(day) + pd.Timedelta(days=1)
    # BEGIN SOLUTION
    return pa.DataFrameSchema(
        {
            "shipment_id": pa.Column(str, pa.Check.str_matches(r"^MX\d{10}$", name="shipment_id not in the MX form", error="shipment_id not in the MX form")),
            "customer_id": pa.Column(str),
            "dest_hub": pa.Column(str, pa.Check.isin(HUBS, name="dest_hub not a known hub", error="dest_hub not a known hub")),
            "route_id": pa.Column(str),
            "created_at": pa.Column("datetime64[ns]", pa.Check.in_range(start, end, include_max=False,
                                                                        name="created_at outside the batch day",
                                                                        error="created_at outside the batch day"),
                                    nullable=True),
            "service": pa.Column(str, pa.Check.isin(["express", "standard", "economy"], name="service not in the list", error="service not in the list")),
            "promised_date": pa.Column("datetime64[ns]", nullable=True),
            "weight_kg": pa.Column(float, [pa.Check.gt(0, name="weight_kg not above 0", error="weight_kg not above 0"),
                                           pa.Check.le(70, name="weight_kg above 70", error="weight_kg above 70")], nullable=True),
            "fee_sar": pa.Column(float, pa.Check.gt(0, name="fee_sar not above 0", error="fee_sar not above 0"), nullable=True),
            "payment": pa.Column(str, pa.Check.isin(["cod", "prepaid"], name="payment not in the list", error="payment not in the list")),
            "cod_amount_sar": pa.Column(float, nullable=True),
            "status": pa.Column(str, pa.Check.isin(["created"], name="status not in the allowed set", error="status not in the allowed set")),
        },
        checks=[pa.Check(lambda d: d.promised_date.isna() | (d.promised_date >= d.created_at.dt.normalize()),
                         name="promised_date before created_at"),
                pa.Check(lambda d: ~d.shipment_id.duplicated(keep=False), name="shipment_id repeated")],
        strict=True, coerce=True,
    )
    # END SOLUTION


# %%
try:
    make_schema("2026-11-01")
except NotImplementedError:
    print("No schema yet: the next cells use the course's reference schema, M.reference_daily_schema.")
    make_schema = lambda day: M.reference_daily_schema(day, HUBS)
schema = make_schema("2026-11-01")
print(len(schema.columns), "columns declared;", sum(len(c.checks) for c in schema.columns.values()) + len(schema.checks),
      "named checks")

# %% [markdown]
# ## 2 · Run it on the good file (3')

# %%
typed1, tfails1 = parse(raw1)
ok1 = make_schema("2026-11-01").validate(typed1, lazy=True)
M.check(len(ok1) == len(raw1) and tfails1.empty, f"the batch of 1 November passes every rule: {len(ok1)} rows load")

# %% [markdown]
# ## 3 · Run it on the defective file and report each rule (6')
#
# `lazy=True` runs every rule before raising, so one run reports all failures, not only the first. The failures
# are in `SchemaErrors.failure_cases`: one row per failing value, with the rule in `check` and the row in `index`.
#
# ✏️ **Exercise** · Write `failures(typed, tfails, day)`: one row per (rule, row) that fails, from both stages: the type
# failures of `parse` and Pandera's `failure_cases`.

# %%
def failures(typed: pd.DataFrame, tfails: pd.DataFrame, day: str) -> pd.DataFrame:
    # BEGIN SOLUTION
    parts = [tfails[["rule", "row"]]]
    try:
        make_schema(day).validate(typed, lazy=True)
    except SchemaErrors as e:
        fc = e.failure_cases
        fc = fc[fc["index"].notna()]
        parts.append(pd.DataFrame({"rule": fc["check"].astype(str), "row": fc["index"].astype(int)}))
    return pd.concat(parts, ignore_index=True).drop_duplicates().reset_index(drop=True)
    # END SOLUTION


# %%
raw2 = read_batch("shipments_2026-11-02.csv")
typed2, tfails2 = parse(raw2)
try:
    f2 = failures(typed2, tfails2, "2026-11-02")
except NotImplementedError:
    f2 = pd.DataFrame(M.reference("d4_4_failures"))
f2 = f2.assign(shipment_id=raw2.shipment_id.loc[f2.row].values)
rep = f2.groupby("rule").agg(rows=("row", "nunique"), example=("shipment_id", "first")).sort_values("rows", ascending=False)
print(rep.to_string())
found = {(r, s) for r, s in zip(f2.rule, f2.shipment_id)}
M.check(set(map(tuple, PLANTED)) <= found and len(rep) == len({r for r, _ in PLANTED}),
        f"{len(rep)} rules fail on 2 November, and every planted defect is caught by its own rule")

# %% [markdown]
# 🔍 A weight of `"0.54kg"` is reported as *not a number* and not as *above 70*. Why is that the order you want?

# %% [markdown]
# ## 4 · Quarantine rows or reject the batch (8')
#
# The decision rule, written before looking at the data:
#
# - **Reject the batch** (load nothing, tell the producer) when a structure rule fails, or when more than 10% of the
#   rows fail any rule: then the file itself is wrong.
# - Otherwise **quarantine** the failing rows with their reasons, load the rest, and send the quarantine file back.
#
# ✏️ **Exercise** · Write `decide(name)`: returns `("load", rows_loaded, quarantine_frame)` or
# `("reject", 0, reason_text)`.

# %%
def decide(name: str):
    day = name.removeprefix("shipments_").removesuffix(".csv")
    raw = read_batch(name)
    # BEGIN SOLUTION
    if list(raw.columns) != COLUMNS:
        missing = sorted(set(COLUMNS) - set(raw.columns))
        extra = sorted(set(raw.columns) - set(COLUMNS))
        return "reject", 0, f"structure: missing {missing}, unexpected {extra}"
    typed, tfails = parse(raw)
    f = failures(typed, tfails, day)
    bad = sorted(f.row.unique())
    if len(bad) > 0.10 * len(raw):
        return "reject", 0, f"{len(bad)} of {len(raw)} rows fail: more than 10%"
    reasons = f.groupby("row").rule.agg(lambda r: "; ".join(sorted(set(r))))
    return "load", len(raw) - len(bad), raw.loc[bad].assign(reason=reasons.loc[bad].values)
    # END SOLUTION


# %%
results = {}
for name in ["shipments_2026-11-01.csv", "shipments_2026-11-02.csv", "shipments_2026-11-03.csv"]:
    try:
        results[name] = decide(name)
    except NotImplementedError:
        results[name] = ("not decided", 0, "")
    verdict, n, detail = results[name]
    print(f"{name}: {verdict}, {n} rows load" + ("" if isinstance(detail, pd.DataFrame) else f" ({detail})"))
q = results["shipments_2026-11-02.csv"][2]
if isinstance(q, pd.DataFrame):
    print(q[["shipment_id", "created_at", "weight_kg", "fee_sar", "dest_hub", "status", "reason"]].to_string(index=False))
    q.to_csv(M.lab_dir("D4_4") / "quarantine_2026-11-02.csv", index=False)
M.check([v for v, _, _ in results.values()] == ["load", "load", "reject"],
        "1 November loads; 2 November loads with its failing rows quarantined; 3 November is rejected")

# %% [markdown]
# 🔍 How many rows of 2 November are quarantined, and how far is that from the 10% line? Would you move the line?

# %% [markdown]
# ## ✱ Stretch · The same rules as plain assertions
#
# A validation library is a convenience. Write three of the rules as plain pandas expressions and count their
# failing rows on 2 November.

# %%
def plain_rules() -> dict:
    # BEGIN SOLUTION
    t = typed2
    return {"shipment_id repeated": int(t.shipment_id.duplicated(keep=False).sum()),
            "dest_hub not a known hub": int((~t.dest_hub.isin(HUBS)).sum()),
            "weight_kg above 70": int((t.weight_kg > 70).sum())}
    # END SOLUTION


try:
    print(plain_rules())
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Why `lazy=True`?
#    <details><summary>Answer</summary>Without it the validation stops at the first failure, and the producer fixes one
#    problem per day. With it, one run reports every failing rule.</details>
# 2. The 3 November file has no `fee_sar` column. Quarantine or reject?
#    <details><summary>Answer</summary>Reject: no row can be right when a column is missing. Quarantine is for rows that
#    fail in a file whose structure is sound.</details>
# 3. Why write the 10% line before looking at the batch?
#    <details><summary>Answer</summary>So the decision is a rule, not a judgement made after seeing which answer is
#    convenient: the same file always gets the same verdict.</details>
#
# **Carry forward.** `artifacts/D4_4/quarantine_2026-11-02.csv`: the LO5 evidence. The capstone runs rules like these
# on three daily batches of its own extract.
