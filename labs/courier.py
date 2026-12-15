"""Shared helpers of the FN-104 labs (case: a parcel courier company).

    import courier as M
    con = M.db()                 # an in-memory DuckDB database with the six operational tables
    M.check(cond, "message")     # prints a pass or a fail mark, never stops the notebook
    M.reference("name")          # a supplied reference result, for the safety-net cells
    M.lab_dir("D3_2")            # a scratch folder for one lab's outputs, under artifacts/
"""

from __future__ import annotations

import json
import os
from pathlib import Path

LABS = Path(__file__).resolve().parent
DATA = LABS / "data"
DB = DATA / "db"
RAW = DATA / "raw"
REF = DATA / "reference"
QUICK = os.environ.get("MX_QUICK", "") not in ("", "0")
TABLES = ["hubs", "routes", "couriers", "customers", "shipments", "delivery_attempts"]


def pick(full, quick):
    """The small value in quick mode (MX_QUICK=1), the full one otherwise."""
    return quick if QUICK else full


def posix(path) -> str:
    """A path as DuckDB likes it on every system."""
    return Path(path).as_posix()


def ensure_data():
    """Write data/ with the generator if it is missing (a fresh clone has it; this is a fallback)."""
    if not (DB / "shipments.csv").exists():
        import courier_data
        courier_data.course(force=True)


def db(root: Path | None = None):
    """A fresh in-memory DuckDB connection holding the six tables: the reference state of every SQL lab."""
    import duckdb

    ensure_data()
    root = Path(root) if root else DB
    con = duckdb.connect()
    con.execute((root / "schema.sql").read_text(encoding="utf-8"))
    for t in TABLES:
        con.execute(f"INSERT INTO {t} SELECT * FROM read_csv('{posix(root / (t + '.csv'))}', header=true, "
                    f"all_varchar=true, nullstr='')")
    return con


def check(ok: bool, message: str) -> bool:
    print(("✅ " if ok else "❌ ") + message)
    return bool(ok)


def reference(name: str):
    """A reference result written by _tools/make_reference.py (JSON, CSV or Parquet)."""
    for ext in (".json", ".parquet", ".csv"):
        p = REF / f"{name}{ext}"
        if p.exists():
            if ext == ".json":
                return json.loads(p.read_text(encoding="utf-8"))
            import pandas as pd
            return pd.read_parquet(p) if ext == ".parquet" else pd.read_csv(p, dtype=str)
    raise FileNotFoundError(f"no reference named {name} in data/reference/")


def lab_dir(name: str) -> Path:
    """artifacts/<name>/: where a lab writes its own files, so data/ never changes."""
    p = LABS / "artifacts" / name
    p.mkdir(parents=True, exist_ok=True)
    return p


def rows(con, sql: str):
    """All rows of a query as a list of tuples."""
    return con.execute(sql).fetchall()


def scalar(con, sql: str):
    """The single value a query returns."""
    return con.execute(sql).fetchall()[0][0]


def reference_daily_schema(day: str, hubs: list[str]):
    """The course's schema for a daily shipments batch (Lab 4.4), used when a lab cell is not yet written."""
    import pandas as pd
    import pandera.pandas as pa

    start, end = pd.Timestamp(day), pd.Timestamp(day) + pd.Timedelta(days=1)
    return pa.DataFrameSchema(
        {
            "shipment_id": pa.Column(str, pa.Check.str_matches(r"^MX\d{10}$", name="shipment_id not in the MX form", error="shipment_id not in the MX form")),
            "customer_id": pa.Column(str),
            "dest_hub": pa.Column(str, pa.Check.isin(hubs, name="dest_hub not a known hub", error="dest_hub not a known hub")),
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
