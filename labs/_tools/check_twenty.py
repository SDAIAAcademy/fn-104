"""Score a query file against the twenty questions of the courier company's operations team (the LO2 evidence).

    uv run python _tools/check_twenty.py                         # twenty_questions.sql on the course database
    uv run python _tools/check_twenty.py my_queries.sql
    uv run python _tools/check_twenty.py my_queries.sql --db capstone/raw_live/db --reference <reference queries>

The file holds one query per question, each under a line that starts with "-- Q01" to "-- Q20". A result
matches when it has the same number of columns and the same rows as the reference: row order, column names and
differences below 0.01 are ignored. On the course database the references are the supplied results in
data/reference/twenty_questions.json. With --reference the assessor gives a second query file, and both files are
run on the database named by --db, which can be one the participant has not seen.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LABS))
import courier as M  # noqa: E402

HEADER = re.compile(r"^--\s*Q(\d{2})\b")
NEEDED = 16


def read_queries(path: Path) -> dict[str, str]:
    """The queries of a file by question id; a block with no SQL is left out."""
    blocks: dict[str, list[str]] = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = HEADER.match(line)
        if m:
            current = f"Q{m.group(1)}"
            blocks[current] = []
        elif current and not line.lstrip().startswith("--"):
            blocks[current].append(line)
    out = {}
    for q, lines in blocks.items():
        sql = "\n".join(lines).strip().rstrip(";").strip()
        if sql:
            out[q] = sql
    return out


def cell(v):
    if v is None:
        return None
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (int, float, Decimal)):
        return round(float(v), 4)
    if isinstance(v, (dt.datetime, dt.date)):
        return str(v)[:19].removesuffix(" 00:00:00")
    return str(v)


def run(con, sql: str) -> list[list]:
    return [[cell(v) for v in row] for row in con.execute(sql).fetchall()]


def key(row):
    return [(0, "") if v is None else (1, f"{v:020.4f}") if isinstance(v, float) else (2, str(v)) for v in row]


def same(got: list[list], exp: list[list]) -> tuple[bool, str]:
    if len(got) != len(exp):
        return False, f"{len(got)} rows instead of {len(exp)}"
    if got and exp and len(got[0]) != len(exp[0]):
        return False, f"{len(got[0])} columns instead of {len(exp[0])}"
    for g, e in zip(sorted(got, key=key), sorted(exp, key=key)):
        for a, b in zip(g, e):
            if isinstance(a, float) and isinstance(b, float):
                if abs(a - b) >= 0.01:
                    return False, f"{g} instead of {e}"
            elif a != b:
                return False, f"{g} instead of {e}"
    return True, ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", nargs="?", default="twenty_questions.sql")
    ap.add_argument("--db", default=None, help="a folder with the six tables as CSV and schema.sql (default: data/db)")
    ap.add_argument("--reference", default=None, help="a query file whose results are the references")
    ap.add_argument("--write-reference", action="store_true",
                    help="write data/reference/twenty_questions.json from --reference, on the course database")
    a = ap.parse_args()

    con = M.db(Path(a.db).resolve() if a.db else None)
    if a.reference:
        expected = {q: run(con, sql) for q, sql in read_queries(Path(a.reference)).items()}
    else:
        if a.db:
            ap.error("--db needs --reference: the supplied results are those of the course database")
        expected = M.reference("twenty_questions")
    if a.write_reference:
        if a.db or not a.reference:
            ap.error("--write-reference needs --reference and the course database")
        p = M.REF / "twenty_questions.json"
        p.write_text(json.dumps(expected, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n",
                     encoding="utf-8", newline="\n")
        print(f"wrote {p.relative_to(LABS).as_posix()}: {len(expected)} results")
        return 0

    mine = read_queries(Path(a.file))
    right = 0
    for q in sorted(expected):
        if q not in mine:
            print(f"{q}  --  not answered")
            continue
        try:
            got = run(con, mine[q])
        except Exception as e:  # a query that does not run is a wrong answer, not a crash
            print(f"{q}  ❌  does not run: {str(e).splitlines()[0][:110]}")
            continue
        exp = [[round(v, 4) if isinstance(v, float) else v for v in row] for row in expected[q]]
        ok, why = same(got, exp)
        right += ok
        print(f"{q}  {'✅' if ok else '❌'}  {why}")
    print(f"{right} of {len(expected)} match the reference results "
          f"(the evidence for LO2 asks for at least {NEEDED} of 20)")
    return 0 if right >= NEEDED else 1


if __name__ == "__main__":
    sys.exit(main())
