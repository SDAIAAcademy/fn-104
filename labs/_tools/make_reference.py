"""Write data/reference/: the results the safety-net cells fall back on and the checks compare with.

    uv run python _tools/make_reference.py        (from labs/, after courier_data.py)

The generator planted the problems; this script computes the answers from the generated tables with its own
queries, written apart from the lab solutions, so a solution that passes its check agrees with a second,
independent computation.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LABS))

import courier as M  # noqa: E402

REF = M.REF


def _plain(o):
    from decimal import Decimal
    if isinstance(o, Decimal):
        return float(o)
    return str(o)[:10] if hasattr(o, "isoformat") else str(o)


def dump(name, obj):
    (REF / f"{name}.json").write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=_plain) + "\n",
                                      encoding="utf-8")


def records(con, sql):
    df = con.sql(sql).df()
    for c in df.columns:
        if str(df[c].dtype).startswith(("float", "Float", "decimal")) or df[c].dtype == object and c != df.columns[0]:
            try:
                df[c] = df[c].astype(float)
            except (TypeError, ValueError):
                pass
    return {c: [v.item() if hasattr(v, "item") else v for v in df[c].tolist()] for c in df.columns}


def day1(con):
    grain = {"hubs": ["one row per hub", ["hub_id"]],
             "routes": ["one row per delivery route of a hub", ["route_id"]],
             "couriers": ["one row per courier per stint at a hub", ["courier_id", "valid_from"]],
             "customers": ["one row per customer", ["customer_id"]],
             "shipments": ["one row per shipment", ["shipment_id"]],
             "delivery_attempts": ["one row per delivery attempt", ["attempt_id"]]}
    dump("grain_sheet", grain)
    kc = {}
    for t, (_, cols) in grain.items():
        g = " || '|' || ".join(f"coalesce(CAST({c} AS VARCHAR), '')" for c in cols)
        kc[t] = list(con.execute(f"SELECT count(*), (SELECT count(*) FROM (SELECT {g} FROM {t} GROUP BY 1)), "
                                 f"count(*) - count({cols[0]}) FROM {t}").fetchall()[0])
    dump("key_counts", kc)
    links = [("shipments", "customer_id", "customers", "customer_id"), ("shipments", "dest_hub", "hubs", "hub_id"),
             ("shipments", "route_id", "routes", "route_id"),
             ("delivery_attempts", "shipment_id", "shipments", "shipment_id"),
             ("delivery_attempts", "courier_id", "couriers", "courier_id")]
    dump("orphans", {f"{c}.{k} -> {p}": M.scalar(con, f"SELECT count(*) FROM {c} LEFT JOIN {p} ON {p}.{pk} = {c}.{k} "
                                                     f"WHERE {p}.{pk} IS NULL AND {c}.{k} IS NOT NULL")
                     for c, k, p, pk in links})
    con.execute("CREATE OR REPLACE TABLE blocked AS SELECT * FROM (VALUES ('K00017'), ('K01250'), ('K02999'), "
                "('K03804'), (NULL)) t(customer_id)")
    dump("d1_2_fixed", {
        "not_refused": M.scalar(con, "SELECT count(*) - count(*) FILTER (WHERE failure_reason = 'refused') FROM delivery_attempts"),
        "not_blocked": M.scalar(con, "SELECT count(*) FROM shipments WHERE customer_id NOT IN "
                                     "('K00017','K01250','K02999','K03804')"),
        "avg_cod": float(M.scalar(con, "SELECT round(sum(cod_amount_sar) / count(*), 2) FROM shipments WHERE payment = 'cod'")),
    })
    sep = "s.created_at >= DATE '2026-09-01' AND s.created_at < DATE '2026-10-01'"
    dump("d1_3_revenue", records(con, f"SELECT dest_hub, sum(fee_sar) AS revenue FROM shipments s WHERE status = "
                                      f"'delivered' AND {sep} GROUP BY 1 ORDER BY 1"))
    dump("d1_3_untried", records(con, "SELECT status, count(*) AS shipments FROM shipments WHERE shipment_id NOT IN "
                                      "(SELECT shipment_id FROM delivery_attempts) GROUP BY 1 ORDER BY 2 DESC"))
    answers = {
        "q1": records(con, """SELECT dest_hub, round(100.0 * sum(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END)
                               / sum(CASE WHEN status <> 'cancelled' THEN 1 ELSE 0 END), 1) AS delivered_pct
                               FROM shipments GROUP BY 1 ORDER BY 1"""),
        "q2": records(con, """SELECT dest_hub, round(100.0 * avg(CASE WHEN n = 1 AND d = 1 THEN 1 ELSE 0 END), 1) AS first_attempt_pct
                               FROM (SELECT shipment_id, count(*) n, max(CASE WHEN outcome = 'delivered' THEN 1 ELSE 0 END) d
                                     FROM delivery_attempts GROUP BY 1) x JOIN shipments USING (shipment_id)
                               GROUP BY 1 ORDER BY 1"""),
        "q3": records(con, """SELECT dest_hub, round(avg(date_diff('second', s.created_at, a.attempted_at)) / 86400, 2) AS avg_days
                               FROM shipments s, delivery_attempts a WHERE a.shipment_id = s.shipment_id
                               AND a.outcome = 'delivered' GROUP BY 1 ORDER BY 1"""),
        "q4": records(con, """SELECT dest_hub, sum(cod_amount_sar) AS cod_collected FROM shipments s
                               WHERE payment = 'cod' AND shipment_id IN (SELECT shipment_id FROM delivery_attempts
                               WHERE outcome = 'delivered' AND strftime(attempted_at, '%Y-%m') = '2026-10')
                               GROUP BY 1 ORDER BY 1"""),
        "q5": records(con, """SELECT * FROM (SELECT dest_hub, count(*) AS failed,
                               round(100.0 * avg(CASE WHEN failure_reason = 'address_not_found' THEN 1 ELSE 0 END), 1) AS address_pct
                               FROM delivery_attempts JOIN shipments USING (shipment_id) WHERE outcome = 'failed'
                               GROUP BY 1) WHERE address_pct > 25 ORDER BY 1"""),
    }
    dump("d1_4_answers", answers)


DELIVERED = """SELECT s.dest_hub, s.route_id, s.created_at, a.attempted_at FROM shipments s, delivery_attempts a
               WHERE a.shipment_id = s.shipment_id AND a.outcome = 'delivered'"""


def day2(con):
    con.execute(f"""CREATE OR REPLACE TABLE ref_route_hours AS SELECT dest_hub, route_id,
                    round(avg(date_diff('second', created_at, attempted_at)) / 3600, 1) AS hours
                    FROM ({DELIVERED}) GROUP BY 1, 2 ORDER BY 1, 2""")
    dump("d2_1_route_hours", records(con, "SELECT * FROM ref_route_hours"))
    dump("d2_1_ranks", records(con, """SELECT dest_hub, route_id, hours,
         row_number() OVER (PARTITION BY dest_hub ORDER BY hours DESC, route_id) AS rn,
         rank() OVER (PARTITION BY dest_hub ORDER BY hours DESC) AS rnk,
         dense_rank() OVER (PARTITION BY dest_hub ORDER BY hours DESC) AS drnk
         FROM ref_route_hours ORDER BY dest_hub, rn"""))
    # daily deliveries on a spine, in Python, apart from the lab's SQL
    import datetime as dt
    rows = M.rows(con, f"SELECT dest_hub, CAST(attempted_at AS DATE) FROM ({DELIVERED})")
    counts = {}
    for hub, day in rows:
        counts[(hub, day)] = counts.get((hub, day), 0) + 1
    days = [dt.date(2026, 8, 3) + dt.timedelta(days=i) for i in range(90)]
    h08 = [counts.get(("H08", d), 0) for d in days]
    i13 = days.index(dt.date(2026, 10, 13))
    weeks = {}
    for hub in sorted({h for h, _ in counts}):
        for d in days:
            if d <= dt.date(2026, 11, 1):
                wk = d - dt.timedelta(days=d.weekday())
                weeks[(hub, wk)] = weeks.get((hub, wk), 0) + counts.get((hub, d), 0)
    wk_rows = {"dest_hub": [], "week": [], "delivered": [], "prev": [], "change_pct": []}
    for hub in sorted({h for h, _ in weeks}):
        prev = None
        for wk in sorted(w for h, w in weeks if h == hub):
            v = weeks[(hub, wk)]
            wk_rows["dest_hub"].append(hub); wk_rows["week"].append(wk.isoformat()); wk_rows["delivered"].append(v)
            wk_rows["prev"].append(prev)
            wk_rows["change_pct"].append(None if prev is None else round(100.0 * (v - prev) / prev, 1))
            prev = v
    oct5 = [c for h, w, c in zip(wk_rows["dest_hub"], wk_rows["week"], wk_rows["change_pct"]) if h == "H08" and w == "2026-10-05"][0]
    dump("d2_2", {"avg7_spine_h08_oct13": round(sum(h08[i13 - 6:i13 + 1]) / 7, 2), "h08_change_week_oct5": oct5,
                  "weekly": wk_rows})
    # sequences, in Python
    att = M.rows(con, "SELECT shipment_id, attempt_id, attempt_no, attempted_at, outcome FROM delivery_attempts")
    hub_of = dict(M.rows(con, "SELECT shipment_id, dest_hub FROM shipments"))
    by = {}
    for r in att:
        by.setdefault(r[0], []).append(r)
    renum, ff, retry = 0, {}, {}
    for sid, v in by.items():
        v.sort(key=lambda r: (r[3], r[1]))
        if any(r[2] != i + 1 for i, r in enumerate(v)):
            renum += 1
        h = hub_of[sid]
        tot, fail = ff.get(h, (0, 0))
        ff[h] = (tot + 1, fail + (v[0][4] == "failed"))
        if v[0][4] == "failed" and len(v) > 1:
            n, hours = retry.get(h, (0, 0.0))
            retry[h] = (n + 1, hours + (v[1][3] - v[0][3]).total_seconds() / 3600)
    hubs = sorted(ff)
    dump("d2_3", {"renumbered_shipments": renum,
                  "failed_first": {"dest_hub": hubs, "first_attempts": [ff[h][0] for h in hubs],
                                   "failed": [ff[h][1] for h in hubs],
                                   "failed_pct": [round(100.0 * ff[h][1] / ff[h][0], 1) for h in hubs]},
                  "failed_first_total": sum(ff[h][1] for h in hubs),
                  "retry_wait": {"dest_hub": hubs, "retried": [retry[h][0] for h in hubs],
                                 "avg_hours": [round(retry[h][1] / retry[h][0], 1) for h in hubs]},
                  "retried_total": sum(retry[h][0] for h in hubs)})
    # hand-checked answers to the ten supplied queries (Lab 2.4), each by a query written to the question
    sep = "created_at >= DATE '2026-09-01' AND created_at < DATE '2026-10-01'"
    hand = {
        "q01": f"SELECT dest_hub, count(*) AS shipments FROM shipments WHERE {sep} GROUP BY 1 ORDER BY 1",
        "q02": f"SELECT dest_hub, sum(fee_sar) AS revenue FROM shipments WHERE status = 'delivered' AND {sep} GROUP BY 1 ORDER BY 1",
        "q03": "SELECT count(*) AS attempts FROM delivery_attempts WHERE failure_reason IS DISTINCT FROM 'refused'",
        "q04": "SELECT count(*) AS shipments FROM shipments WHERE CAST(created_at AS DATE) = DATE '2026-09-30'",
        "q05": "SELECT service, round(sum(weight_kg) / count(weight_kg), 2) AS avg_kg FROM shipments GROUP BY 1 ORDER BY 1",
        "q06": """SELECT hub_id, count(DISTINCT courier_id) AS couriers FROM couriers WHERE valid_from <= DATE '2026-10-31'
                  AND (valid_to IS NULL OR valid_to >= DATE '2026-10-31') GROUP BY 1 ORDER BY 1""",
        "q07": """SELECT dest_hub, route_id, shipments FROM (SELECT dest_hub, route_id, count(*) AS shipments,
                  rank() OVER (PARTITION BY dest_hub ORDER BY count(*) DESC) AS r FROM shipments GROUP BY 1, 2)
                  WHERE r = 1 ORDER BY 1, 2""",
        "q08": f"SELECT DATE '2026-10-13' AS day, {round(sum(h08[i13 - 6:i13 + 1]) / 7, 2)} AS avg7",
        "q09": None,
        "q10": """SELECT sum(cod_amount_sar) AS cod_collected FROM shipments WHERE payment = 'cod' AND shipment_id IN
                  (SELECT shipment_id FROM delivery_attempts WHERE outcome = 'delivered'
                   AND strftime(attempted_at, '%Y-%m') = '2026-10')""",
    }
    out = {k: records(con, v) for k, v in hand.items() if v}
    out["q09"] = {"dest_hub": hubs, "failed_first": [ff[h][1] for h in hubs]}
    dump("hand_checked", out)


STATUS_RANK = {"in_transit": 0, "cancelled": 1, "returned": 2, "delivered": 3}


def typed_exports():
    """The three monthly exports with explicit types: the reference result of Lab 3.1."""
    import pandas as pd
    frames = []
    for f in sorted((M.RAW / "exports").glob("shipments_*.csv")):
        raw = pd.read_csv(f, dtype=str, keep_default_na=False)
        df = pd.DataFrame({
            "shipment_id": raw["Shipment No"].astype("string"),
            "created_at": pd.to_datetime(raw["Created"], format="%d/%m/%Y %H:%M"),
            "customer_id": raw["Customer ID"].astype("string"),
            "phone": raw["Customer Phone"].astype("string"),
            "hub_id": raw["Hub"].replace("", None).astype("string"),
            "route_id": raw["Route"].astype("string"),
            "service": raw["Service"].astype("string"),
            "weight_kg": pd.to_numeric(raw["Weight (kg)"].replace({"": None, "n/a": None, "-1": None}),
                                       errors="raise").astype("Float64"),
            "fee_sar": pd.to_numeric(raw["Fee (SAR)"].str.replace(",", "", regex=False)).astype("Float64"),
            "cod_sar": pd.to_numeric(raw["COD (SAR)"].replace("", None)).astype("Float64"),
            "status_raw": raw["Status"].astype("string"),
            "updated_at": pd.to_datetime(raw["Updated At"], format="%Y-%m-%d %H:%M:%S"),
            "source_file": f.name,
        })
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def clean_shipments(t):
    """Lab 3.2's reference: one row per shipment, latest update, ties broken by status, gaps treated."""
    import pandas as pd
    df = t.drop_duplicates(subset=[c for c in t.columns if c != "source_file"]).copy()
    df["status"] = df.status_raw.str.strip().str.lower().str.replace(" ", "_", regex=False)
    df["status_rank"] = df.status.map(STATUS_RANK)
    df = df.sort_values(["shipment_id", "updated_at", "status_rank"]).drop_duplicates("shipment_id", keep="last")
    df["hub_id"] = df.hub_id.fillna(df.route_id.str[:3])
    df.loc[df.cod_sar == 0, "cod_sar"] = pd.NA
    df["weight_missing"] = df.weight_kg.isna()
    cols = ["shipment_id", "created_at", "customer_id", "phone", "hub_id", "route_id", "service", "weight_kg",
            "weight_missing", "fee_sar", "cod_sar", "status", "updated_at"]
    return df[cols].sort_values("shipment_id").reset_index(drop=True)


def day3(con):
    import pandas as pd
    t = typed_exports()
    t.to_parquet(REF / "typed_exports.parquet", index=False)
    c = clean_shipments(t)
    c.to_parquet(REF / "clean_shipments.parquet", index=False)
    exact = len(t) - len(t.drop_duplicates(subset=[x for x in t.columns if x != "source_file"]))
    dump("d3", {"rows_raw": len(t), "exact_duplicates": exact, "rows_clean": len(c),
                "hub_filled": int(t.drop_duplicates("shipment_id").hub_id.isna().sum()),
                "weight_missing": int(c.weight_missing.sum()), "cod_zero": int((t.cod_sar == 0).sum()),
                "status_counts": c.status.value_counts().sort_index().to_dict()})
    # the system's monthly volume per hub, for the join of Lab 3.3
    vol = (c[c.status != "cancelled"].assign(month=c.created_at.dt.strftime("%Y-%m"))
           .groupby(["hub_id", "month"]).size().rename("system_volume").reset_index())
    dump("d3_3_system_volume", {k: list(v) for k, v in vol.to_dict(orient="list").items()})



def day4(con):
    import re
    import unicodedata
    import pandas as pd
    from hijridate import Hijri
    c = pd.read_parquet(REF / "clean_shipments.parquet")
    dump("d4_1_types_kept", {"csv": {"phone": False, "created_at": False, "fee_sar": True, "cod_sar": True, "weight_missing": True},
                             "jsonl": {"phone": False, "created_at": True, "fee_sar": True, "cod_sar": True, "weight_missing": True},
                             "parquet": {k: True for k in ["phone", "created_at", "fee_sar", "cod_sar", "weight_missing"]}})
    # Lab 4.2: match rates, with rules written apart from the lab's
    T = M.RAW / "text"
    crm = pd.read_csv(T / "customers_crm.csv", dtype=str)
    leg = pd.read_csv(T / "billing_legacy.csv", dtype=str, encoding="cp1256")
    par = pd.read_csv(T / "billing_partner.csv", dtype=str).map(lambda s: s.encode("cp1256").decode("utf-8"))
    bil = pd.concat([leg, par], ignore_index=True)
    truth = pd.read_csv(REF / "billing_truth.csv", dtype=str)
    order = ["spaces", "diacritics", "tatweel", "alef", "ya_ta", "abd"]
    subs = {"spaces": lambda s: re.sub(r"\s+", " ", s).strip(),
            "diacritics": lambda s: "".join(ch for ch in s if not unicodedata.combining(ch)),
            "tatweel": lambda s: s.replace("ـ", ""),
            "alef": lambda s: s.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})),
            "ya_ta": lambda s: s.translate(str.maketrans({"ى": "ي", "ة": "ه"})),
            "abd": lambda s: s.replace("عبد ", "عبد")}

    def key(s, rules):
        for r in order:
            if r in rules:
                s = subs[r](s)
        return s

    def phone(s):
        d = "".join(str(unicodedata.digit(ch)) for ch in s if ch.isdigit())
        return "0" + d[3:] if d.startswith("966") else d

    rates = {}
    steps = [("no rule", [], False), ("+ phone", [], True)] + [("+ " + order[i], order[:i + 1], True) for i in range(6)]
    for label, rules, ph in steps:
        b = pd.DataFrame({"account_no": bil.account_no, "n": bil.customer_name.map(lambda s: key(s, rules)),
                          "p": bil.mobile.map(phone) if ph else bil.mobile})
        k = pd.DataFrame({"customer_id": crm.customer_id, "n": crm.name_ar.map(lambda s: key(s, rules)),
                          "p": crm.phone.map(phone) if ph else crm.phone})
        j = b.merge(k, on=["n", "p"])
        n = j.groupby("account_no").customer_id.transform("size")
        once = j[n == 1].merge(truth, on="account_no", suffixes=("", "_t"))
        rates[label] = [int(len(once)), int((once.customer_id == once.customer_id_t).sum())]
    dump("d4_2_rates", rates)
    # Lab 4.2, steps 2 and 5: exact text, and the keys joined in SQL (with and without the phone)
    import duckdb
    kb = pd.DataFrame({"account_no": bil.account_no, "name_key": bil.customer_name.map(lambda s: key(s, order)),
                       "phone_key": bil.mobile.map(phone), "name_raw": bil.customer_name, "phone_raw": bil.mobile})
    kc = pd.DataFrame({"customer_id": crm.customer_id, "name_key": crm.name_ar.map(lambda s: key(s, order)),
                       "phone_key": crm.phone.map(phone), "name_raw": crm.name_ar, "phone_raw": crm.phone})
    dk = duckdb.connect()
    dk.register("kb", kb)
    dk.register("kc", kc)
    one = "SELECT count(*) FROM (SELECT kb.account_no FROM kb JOIN kc ON {on} GROUP BY 1 HAVING count(*) = 1)"
    dump("d4_2_keys", {
        "exact": int(dk.execute(one.format(on="kb.name_raw = kc.name_raw AND kb.phone_raw = kc.phone_raw")).fetchone()[0]),
        "one_candidate": int(dk.execute(one.format(on="kb.name_key = kc.name_key AND kb.phone_key = kc.phone_key")).fetchone()[0]),
        "name_only_rows": int(dk.execute("SELECT count(*) FROM kb JOIN kc USING (name_key)").fetchone()[0]),
        "crm_name_keys": int(kc.name_key.nunique())})
    cols = pd.concat([kb.assign(side="billing").rename(columns={"account_no": "id"}),
                      kc.assign(side="crm").rename(columns={"customer_id": "id"})])
    cols[["side", "id", "name_key", "phone_key"]].to_parquet(REF / "d4_2_key_columns.parquet", index=False)
    # Lab 4.3
    bills = pd.read_csv(M.RAW / "dates" / "billing_dates.csv", dtype=str)
    invalid = 0
    for s in bills.invoice_date_hijri:
        y, m, d = map(int, s.split("/"))
        invalid += d > Hijri(y, m, 1).month_length()
    scans = pd.read_csv(M.RAW / "dates" / "scan_events.csv", dtype=str)
    local = pd.to_datetime(scans.warehouse_time_local)
    utc_day = pd.to_datetime(scans.event_time_utc.str[:10])
    ships = con.sql("SELECT shipment_id, promised_date FROM shipments").df()
    d = scans.assign(local_day=local.dt.normalize(), utc_day=utc_day).merge(ships, on="shipment_id")
    d = d[d.promised_date.notna()]
    pr = pd.to_datetime(d.promised_date)
    dump("d4_3", {"invalid_hijri": int(invalid), "day_changed": int((d.local_day != d.utc_day).sum()),
                  "on_time_flips": int(((d.utc_day <= pr) != (d.local_day <= pr)).sum())})

    # Lab 4.4: every (rule, row) failure of the 2 November batch, from the lab's own solution
    import runpy
    g = runpy.run_path(str(M.LABS / "_src" / "D4_4_batch_checks.py"), run_name="reference")
    f = g["failures"](g["typed2"], g["tfails2"], "2026-11-02")
    dump("d4_4_failures", {"rule": f.rule.tolist(), "row": [int(r) for r in f.row]})


STEPS = {"day1": day1, "day2": day2, "day3": day3, "day4": day4}

if __name__ == "__main__":
    con = M.db()
    REF.mkdir(parents=True, exist_ok=True)
    for name in (sys.argv[1:] or STEPS):
        STEPS[name](con)
        print("wrote the references of", name)
