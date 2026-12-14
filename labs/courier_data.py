"""Generate the synthetic data of the courier company of FN-104, a fictional parcel courier (the case organisation).

    uv run python courier_data.py                  # the course data in data/ (seed 104, Aug to Oct 2026)
    uv run python courier_data.py --capstone       # the capstone extract in capstone/raw/ (seed 2027, Nov 2026)
    uv run python courier_data.py --capstone --seed 31 --month 2026-12 --out capstone/raw_dec

Everything is synthetic: customer names are placeholders (فلان, علان), couriers are labelled by id, and phone
numbers and addresses are drawn with a fixed seed, so every run writes the same bytes. Only the standard library is used, plus hijridate for the
Umm al-Qura dates of the legacy billing file.

The planted problems, and the lab that finds each, are listed in solutions/answer_key.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from hijridate import Gregorian, Hijri

LABS = Path(__file__).resolve().parent

HUBS = [
    # hub_id, name_en, name_ar, city, region, share of volume, base transit hours, first-attempt failure rate
    # Cities are coded labels (City C1 to City C6), not real places.
    ("H01", "City C5 North", "مركز مدينة C5 الشمالي", "City C5", "Central", 0.20, 18, 0.13),
    ("H02", "City C5 South", "مركز مدينة C5 الجنوبي", "City C5", "Central", 0.16, 20, 0.16),
    ("H03", "City C3 North", "مركز مدينة C3 الشمالي", "City C3", "Western", 0.16, 21, 0.15),
    ("H04", "City C3 South", "مركز مدينة C3 الجنوبي", "City C3", "Western", 0.12, 23, 0.18),
    ("H05", "City C2", "مركز مدينة C2", "City C2", "Eastern", 0.12, 22, 0.16),
    ("H06", "City C4", "مركز مدينة C4", "City C4", "Western", 0.10, 26, 0.19),
    ("H07", "City C1", "مركز مدينة C1", "City C1", "Southern", 0.07, 34, 0.26),
    ("H08", "City C6", "مركز مدينة C6", "City C6", "Northern", 0.07, 31, 0.23),
]
DISTRICTS = ["D-01", "D-02", "D-03", "D-04", "D-05", "D-06", "D-07", "D-08",  # coded labels, not real districts
             "D-09", "D-10", "D-11", "D-12", "D-13", "D-14", "D-15", "D-16"]
# Customer names are placeholders built on فلان and علان, not names of people. Lab 4.2 needs name-shaped text,
# so each slot keeps the spelling features the matching rules act on (a hamza on the alef, ta marbuta, a final
# ya, the word that gets diacritics, the compound that gets split). The list lengths are fixed: they set the draws.
FIRST = ["إفلان", "علان", "عبدالفلان", "فلان", "فلان", "فلان", "فلان", "فلانة", "فلانة", "فلان", "فلان", "فلان",
         "فلان", "إفلان", "فلان", "إفلان", "آفلانة", "إفلان", "فلان", "فلانة", "فلاني", "فلان", "فلان", "فلان"]
FATHER = ["علان", "فلان", "فلان", "فلان", "فلان", "إفلان", "فلاني", "فلان", "عبدالفلان", "فلان"]
FAMILY = ["الفلاني", "الفلاني", "الفلاني", "الفلاني", "الفلاني", "الفلاني", "الفلاني", "الفلاني", "الفلاني",
          "الفلاني", "الفلاني", "الفلاني", "الفلاني", "الفلاني", "الإفلاني", "الفلاني", "الفلاني", "الفلاني"]
COURIER_DRAWS = (16, 10)  # couriers are labelled by id; the two draws a name once took are kept
REASONS = [("customer_absent", 45), ("address_not_found", 25), ("access_restricted", 12),
           ("refused", 10), ("damaged", 8)]
SERVICES = [("express", 25, 1, 28.0), ("standard", 60, 3, 18.0), ("economy", 15, None, 12.0)]
CLOSED = {("H08", date(2026, 10, 7))}  # a sandstorm closed hub H08 (City C6) for a day: no attempts there (Lab 2.2)
ARABIC_INDIC = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def courier_label(rng: random.Random, cid: int) -> str:
    for n in COURIER_DRAWS:
        rng.randrange(n)
    return f"Courier C{cid:03d}"


def w_choice(rng: random.Random, pairs):
    total = sum(w for _, w in pairs)
    x = rng.uniform(0, total)
    for item, w in pairs:
        x -= w
        if x <= 0:
            return item
    return pairs[-1][0]


def ts(d: datetime) -> str:
    return d.strftime("%Y-%m-%d %H:%M:%S")


def write_csv(path: Path, header, rows, encoding="utf-8"):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding=encoding) as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


# --------------------------------------------------------------------------------------------- core


def build_world(seed: int, start: date, end: date, n_customers: int, daily: float, id_prefix: str = "MX"):
    """Return the six operational tables as lists of dicts, in a fixed order."""
    rng = random.Random(seed)
    hubs = [dict(hub_id=h[0], name_en=h[1], name_ar=h[2], city=h[3], region=h[4]) for h in HUBS]
    meta = {h[0]: dict(share=h[5], base=h[6], fail=h[7]) for h in HUBS}

    routes = []
    for h in HUBS:
        for n in range(1, 7):
            routes.append(dict(route_id=f"{h[0]}-R{n}", hub_id=h[0], district_ar=DISTRICTS[(n * 3 + int(h[0][1:])) % 16],
                               distance_km=round(rng.uniform(6, 48), 1)))
    route_extra = {r["route_id"]: (r["distance_km"] - 6) / 42 * 14 + rng.uniform(-2, 2) for r in routes}
    route_fail = {r["route_id"]: rng.uniform(-0.04, 0.06) for r in routes}

    # couriers: one row per stint at a hub; six couriers moved hub in mid-September (Lab 1.1)
    couriers, cid = [], 0
    by_hub_couriers = {h[0]: [] for h in HUBS}
    for h in HUBS:
        for _ in range(12):
            cid += 1
            c = dict(courier_id=f"C{cid:03d}", hub_id=h[0],
                     name=courier_label(rng, cid),
                     vehicle=w_choice(rng, [("van", 50), ("motorbike", 35), ("car", 15)]),
                     valid_from=(date(2024, 1, 1) + timedelta(days=rng.randint(0, 560))).isoformat(), valid_to="")
            couriers.append(c)
            by_hub_couriers[h[0]].append(c)
    move_day = date(start.year, start.month, 1) + timedelta(days=45)
    movers = [couriers[i] for i in (3, 17, 30, 44, 61, 85)]
    for m in movers:
        m["valid_to"] = (move_day - timedelta(days=1)).isoformat()
        new_hub = HUBS[(int(m["hub_id"][1:]) + 2) % 8][0]
        stint = dict(m, hub_id=new_hub, valid_from=move_day.isoformat(), valid_to="")
        couriers.append(stint)
        by_hub_couriers[new_hub].append(stint)
    couriers.sort(key=lambda c: (c["courier_id"], c["valid_from"]))

    def courier_for(hub, day):
        pool = [c for c in by_hub_couriers[hub]
                if c["valid_from"] <= day.isoformat() and (c["valid_to"] == "" or day.isoformat() <= c["valid_to"])]
        return rng.choice(pool)["courier_id"]

    # customers
    customers = []
    hub_of_city = {}
    for h in HUBS:
        hub_of_city.setdefault(h[3], []).append(h[0])
    for i in range(1, n_customers + 1):
        hub = w_choice(rng, [(h[0], h[5]) for h in HUBS])
        district = rng.choice(DISTRICTS)
        customers.append(dict(
            customer_id=f"K{i:05d}",
            name_ar=f"{rng.choice(FIRST)} {rng.choice(FATHER)} {rng.choice(FAMILY)}",
            phone="05" + "".join(str(rng.randint(0, 9)) for _ in range(8)),
            city=[h for h in HUBS if h[0] == hub][0][3],
            district_ar="" if rng.random() < 0.03 else district,
            address_ar=f"حي {district}، شارع {rng.randint(1, 60)}، مبنى {rng.randint(1, 400)}",
            home_hub=hub,
        ))
    cust_by_hub = {h[0]: [c for c in customers if c["home_hub"] == h[0]] for h in HUBS}

    shipments, attempts = [], []
    cutoff = datetime.combine(end + timedelta(days=1), datetime.min.time())
    day, aid = start, 0
    while day <= end:
        wd = day.weekday()  # Monday 0 ... Friday 4
        factor = {4: 0.6, 5: 0.85}.get(wd, 1.0)
        n_day = int(daily * factor * rng.uniform(0.9, 1.1))
        for seq in range(1, n_day + 1):
            hub = w_choice(rng, [(h[0], h[5]) for h in HUBS])
            cust = rng.choice(cust_by_hub[hub])
            route = f"{hub}-R{rng.randint(1, 6)}"
            created = datetime.combine(day, datetime.min.time()) + timedelta(minutes=rng.randint(7 * 60, 22 * 60))
            service, _, days_promised, base_fee = w_choice(rng, [((s[0], s[1], s[2], s[3]), s[1]) for s in SERVICES])
            weight = round(min(30.0, math.exp(rng.gauss(0.6, 0.8))), 2)
            fee = round(base_fee + 1.5 * weight + (rng.choice([0, 0, 0, 5]) if service != "economy" else 0), 2)
            if rng.random() < 0.004:  # a few bulky freight shipments
                weight = round(rng.uniform(40, 70), 1)
                fee = round(1000 + rng.uniform(0, 900), 2)
            payment = "cod" if rng.random() < 0.4 else "prepaid"
            cod = round(rng.uniform(40, 900), 2) if payment == "cod" else None
            if payment == "prepaid" and rng.random() < 0.02:
                cod = 0.0  # a prepaid shipment with 0 instead of NULL (Lab 1.2)
            sid = f"{id_prefix}{day:%y%m%d}{seq:04d}"
            s = dict(shipment_id=sid, customer_id=cust["customer_id"], origin_hub=rng.choice(HUBS)[0], dest_hub=hub,
                     route_id=route, created_at=created, service=service,
                     promised_date=(created.date() + timedelta(days=days_promised)) if days_promised else None,
                     weight_kg=None if rng.random() < 0.015 else weight, fee_sar=fee, payment=payment,
                     cod_amount_sar=cod, status=None)
            shipments.append(s)
            if rng.random() < 0.015:
                s["status"] = "cancelled"
                continue
            # delivery attempts
            hours = meta[hub]["base"] + route_extra[route] + rng.uniform(-4, 10) - (8 if service == "express" else 0)
            t = created + timedelta(hours=max(3.0, hours))
            if service == "express" and rng.random() < 0.08:
                t = datetime.combine(t.date(), datetime.min.time()) + timedelta(minutes=rng.randint(5, 150))
                if t <= created:
                    t += timedelta(days=1)
            elif not (8 <= t.hour < 23):
                t = datetime.combine(t.date() + timedelta(days=1 if t.hour >= 23 else 0), datetime.min.time()) \
                    + timedelta(hours=rng.uniform(8.5, 12))
            p_fail = meta[hub]["fail"] + route_fail[route]
            outcome_status = None
            for n in range(1, 4):
                while (hub, t.date()) in CLOSED:
                    t += timedelta(days=1)
                if t >= cutoff:
                    break
                fail = rng.random() < (p_fail if n == 1 else 0.3)
                aid += 1
                attempts.append(dict(attempt_id=aid, shipment_id=sid, courier_id=courier_for(hub, t.date()),
                                     attempt_no=n, attempted_at=t, outcome="failed" if fail else "delivered",
                                     failure_reason=w_choice(rng, REASONS) if fail else None))
                if not fail:
                    outcome_status = "delivered"
                    break
                t = t + timedelta(hours=rng.uniform(20, 30))
                if not (8 <= t.hour < 23):
                    t = datetime.combine(t.date() + timedelta(days=1 if t.hour >= 23 else 0), datetime.min.time()) \
                        + timedelta(hours=rng.uniform(9, 13))
            else:
                outcome_status = "returned"
            s["status"] = outcome_status or "in_transit"
        day += timedelta(days=1)

    # renumbered attempts: the scanner app restarted its counter for a few shipments (Lab 2.3)
    by_ship = {}
    for a in attempts:
        by_ship.setdefault(a["shipment_id"], []).append(a)
    multi = [v for v in by_ship.values() if len(v) >= 2]
    for group in rng.sample(multi, k=max(1, len(multi) // 30)):
        group[0]["attempt_no"], group[1]["attempt_no"] = group[1]["attempt_no"], group[0]["attempt_no"]

    return dict(hubs=hubs, routes=routes, couriers=couriers, customers=customers, shipments=shipments,
                attempts=attempts, rng=rng)


def plant_route_tie(world, hub="H03"):
    """Make two routes of one hub tie on average delivery hours, rounded to one decimal (Lab 2.1)."""
    first = {}
    for a in world["attempts"]:
        if a["outcome"] == "delivered":
            first[a["shipment_id"]] = a
    ships = {s["shipment_id"]: s for s in world["shipments"]}
    per_route = {}
    for sid, a in first.items():
        s = ships[sid]
        if s["dest_hub"] == hub:
            per_route.setdefault(s["route_id"], []).append(a)
    avg = {r: sum((a["attempted_at"] - ships[a["shipment_id"]]["created_at"]).total_seconds() / 3600 for a in v) / len(v)
           for r, v in per_route.items()}
    ranked = sorted(avg, key=lambda r: -avg[r])
    third, fourth = ranked[2], ranked[3]
    target = round(avg[third], 1)
    # move the third route to an exact one-decimal value, then the fourth onto the same value, by shifting every
    # delivery of the route by the same small amount (one large shift on one attempt would date it after the export)
    last_day = max(a["attempted_at"] for a in world["attempts"]).replace(hour=0, minute=0, second=0, microsecond=0)
    for r in (third, fourth):
        v = [a for a in per_route[r] if a["attempted_at"] < last_day] or per_route[r]
        each = timedelta(hours=(target - avg[r]) * len(per_route[r]) / len(v))
        for a in v:
            a["attempted_at"] += each
    return third, fourth


# --------------------------------------------------------------------------------------------- writers


def table_rows(world):
    cust = [{k: v for k, v in c.items() if k != "home_hub"} for c in world["customers"]]
    ships = []
    for s in world["shipments"]:
        ships.append(dict(s, created_at=ts(s["created_at"]),
                          promised_date=s["promised_date"].isoformat() if s["promised_date"] else "",
                          weight_kg="" if s["weight_kg"] is None else f"{s['weight_kg']:.2f}",
                          fee_sar=f"{s['fee_sar']:.2f}",
                          cod_amount_sar="" if s["cod_amount_sar"] is None else f"{s['cod_amount_sar']:.2f}"))
    atts = [dict(a, attempted_at=ts(a["attempted_at"]), failure_reason=a["failure_reason"] or "") for a in world["attempts"]]
    return dict(hubs=world["hubs"], routes=world["routes"], couriers=world["couriers"], customers=cust,
                shipments=ships, delivery_attempts=atts)


SCHEMA_SQL = """-- The six tables of the courier company's operations database, as exported each night.
-- No keys are declared: the export carries none. Lab 1.1 finds the grain of each table.
CREATE TABLE hubs (hub_id VARCHAR, name_en VARCHAR, name_ar VARCHAR, city VARCHAR, region VARCHAR);
CREATE TABLE routes (route_id VARCHAR, hub_id VARCHAR, district_ar VARCHAR, distance_km DOUBLE);
CREATE TABLE couriers (courier_id VARCHAR, hub_id VARCHAR, name VARCHAR, vehicle VARCHAR, valid_from DATE, valid_to DATE);
CREATE TABLE customers (customer_id VARCHAR, name_ar VARCHAR, phone VARCHAR, city VARCHAR, district_ar VARCHAR, address_ar VARCHAR);
CREATE TABLE shipments (shipment_id VARCHAR, customer_id VARCHAR, origin_hub VARCHAR, dest_hub VARCHAR, route_id VARCHAR,
  created_at TIMESTAMP, service VARCHAR, promised_date DATE, weight_kg DECIMAL(6,2), fee_sar DECIMAL(9,2),
  payment VARCHAR, cod_amount_sar DECIMAL(9,2), status VARCHAR);
CREATE TABLE delivery_attempts (attempt_id INTEGER, shipment_id VARCHAR, courier_id VARCHAR, attempt_no INTEGER,
  attempted_at TIMESTAMP, outcome VARCHAR, failure_reason VARCHAR);
"""


def write_db(world, out: Path):
    rows = table_rows(world)
    for name, data in rows.items():
        header = list(data[0].keys())
        write_csv(out / f"{name}.csv", header, [[r[h] if r[h] is not None else "" for h in header] for r in data])
    (out / "schema.sql").write_text(SCHEMA_SQL, encoding="utf-8")


def write_raw_exports(world, out: Path, months):
    """Monthly exports from the dispatch system, with the defects of Labs 3.1, 3.2 and 3.4."""
    rng = random.Random(world["rng"].random())
    cust = {c["customer_id"]: c for c in world["customers"]}
    header = ["Shipment No", "Created", "Customer ID", "Customer Phone", "Hub", "Route", "Service", "Weight (kg)",
              "Fee (SAR)", "COD (SAR)", "Status", "Updated At"]
    status_forms = {"delivered": ["Delivered", "delivered", "DELIVERED", "Delivered "], "returned": ["Returned", "returned"],
                    "in_transit": ["In Transit", "in_transit", "IN TRANSIT"], "cancelled": ["Cancelled", "cancelled"]}
    last_attempt = {}
    for a in world["attempts"]:
        last_attempt[a["shipment_id"]] = a["attempted_at"]

    base = rng.random()

    def row(s, status, updated):
        # one generator per shipment and status, so a shipment exported twice is written twice the same way
        rr = random.Random(f"{base}|{s['shipment_id']}|{status}|{updated}")
        w = s["weight_kg"]
        wtxt = "" if w is None else f"{w:.2f}"
        r = rr.random()
        if w is not None and r < 0.003:
            wtxt = "n/a"
        elif w is not None and r < 0.005:
            wtxt = "-1"
        fee = f"{s['fee_sar']:,.2f}"
        cod = "" if s["cod_amount_sar"] is None else (f"{s['cod_amount_sar']:.2f}" if s["cod_amount_sar"] else "0")
        hub = "" if rr.random() < 0.015 else s["dest_hub"]
        return [s["shipment_id"], s["created_at"].strftime("%d/%m/%Y %H:%M"), s["customer_id"],
                cust[s["customer_id"]]["phone"], hub, s["route_id"], s["service"], wtxt, fee, cod,
                rr.choice(status_forms[status]), ts(updated)]

    planted = {"history_rows": 0, "tie_rows": 0, "overlap_rows": 0}
    for (y, m) in months:
        first = date(y, m, 1)
        nxt = date(y + (m == 12), m % 12 + 1, 1)
        rows = []
        for s in world["shipments"]:
            d = s["created_at"].date()
            if not (first <= d <= nxt):  # the window includes the first day of the next month: overlap
                continue
            final_upd = last_attempt.get(s["shipment_id"], s["created_at"] + timedelta(minutes=5))
            final_upd = final_upd + timedelta(minutes=3)
            if s["status"] in ("delivered", "returned") and rng.random() < 0.015:
                # an earlier status row from the same export: same shipment, older update (Lab 3.2)
                rows.append(row(s, "in_transit", s["created_at"] + timedelta(minutes=20)))
                planted["history_rows"] += 1
                tie = rng.random() < 0.08
            else:
                tie = False
            rows.append(row(s, s["status"], final_upd))
            if tie:
                # an in-transit row with the same update time, after the final one: a tie only a rule breaks (Lab 3.2, 3.4)
                rows.append(row(s, "in_transit", final_upd))
                planted["tie_rows"] += 1
            if d == nxt:
                planted["overlap_rows"] += 1
        write_csv(out / f"shipments_{y}-{m:02d}.csv", header, rows)
    return planted


def write_kpi_sheet(world, out: Path, months):
    """The wide hub-indicator sheet kept by hand by the hub performance lead (Lab 3.3)."""
    rng = random.Random(world["rng"].random())
    names = {"H01": "City C5 North", "H02": "City C5-South", "H03": "City C3 North", "H04": "City C3  South",
             "H05": "City C2", "H06": "City C4", "H07": "City C1", "H08": "City C6"}
    header = ["Hub"]
    for (y, m) in months:
        header += [f"{y}-{m:02d} volume", f"{y}-{m:02d} on-time %", f"{y}-{m:02d} complaints"]
    delivered_on = {}
    for a in world["attempts"]:
        if a["outcome"] == "delivered":
            delivered_on[a["shipment_id"]] = a["attempted_at"].date()
    rows = []
    for h in HUBS:
        r = [names[h[0]]]
        for (y, m) in months:
            sel = [s for s in world["shipments"] if s["dest_hub"] == h[0] and s["created_at"].year == y
                   and s["created_at"].month == m and s["status"] != "cancelled"]
            vol = len(sel)
            if h[0] == "H05" and m == months[1][1]:
                vol += 100  # a hand-typed volume that does not match the system (Lab 3.3)
            promised = [s for s in sel if s["promised_date"] and s["shipment_id"] in delivered_on]
            ontime = sum(delivered_on[s["shipment_id"]] <= s["promised_date"] for s in promised) / max(1, len(promised))
            r += [vol, f"{100 * ontime:.1f}", rng.randint(3, 40)]
        rows.append(r)
    write_csv(out / "hub_kpis_wide.csv", header, rows)


def variant_name(rng, name):
    """A spelling of the same name as another system might hold it (Lab 4.2)."""
    out = name
    if rng.random() < 0.35:
        out = out.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    if rng.random() < 0.2:
        out = out.replace("ة", "ه")
    if rng.random() < 0.2:
        out = out.replace("ي ", "ى ") if "ي " in out else out
    if rng.random() < 0.15:
        parts = out.split(" ")
        out = " ".join(parts[:1] + [parts[1][:1] + "ـ" + parts[1][1:]] + parts[2:])  # tatweel
    if rng.random() < 0.15:
        out = out.replace("علان", "عَلَّان")  # diacritics
    if rng.random() < 0.1:
        out = "  " + out.replace(" ", "  ", 1)  # extra spaces
    return out


def write_text_files(world, out: Path, n_billing=1500, n_partner=300):
    """CRM (UTF-8), legacy billing (Windows-1256) and a partner file that was decoded twice (Lab 4.2)."""
    rng = random.Random(world["rng"].random())
    customers = world["customers"]
    crm_rows = []
    for c in customers:
        name = c["name_ar"]
        if rng.random() < 0.08:
            name = name.replace("عبدالفلان", "عبد الفلان")
        if rng.random() < 0.12:
            name = name.replace("علان", "علّان")
        phone = c["phone"]
        if rng.random() < 0.12:
            phone = phone.translate(ARABIC_INDIC)
        crm_rows.append([c["customer_id"], name, phone, c["city"], c["address_ar"]])
    write_csv(out / "customers_crm.csv", ["customer_id", "name_ar", "phone", "city", "address_ar"], crm_rows)

    chosen = rng.sample(customers, n_billing + n_partner)
    bill_rows, truth = [], []
    for i, c in enumerate(chosen[:n_billing], 1):
        phone = c["phone"]
        r = rng.random()
        if r < 0.3:
            phone = "+966" + phone[1:]
        elif r < 0.45:
            phone = f"{phone[:3]} {phone[3:6]} {phone[6:]}"
        name = variant_name(rng, c["name_ar"])
        if rng.random() < 0.01:
            name = name.split(" ")[0] + " " + rng.choice(FAMILY)  # a genuinely different record: no rule should match it
        acct = f"B{700000 + i}"
        bill_rows.append([acct, name, phone, c["address_ar"].replace("،", ",")])
        truth.append([acct, c["customer_id"]])
    write_csv(out / "billing_legacy.csv", ["account_no", "customer_name", "mobile", "address"], bill_rows,
              encoding="cp1256")

    part_rows = []
    for i, c in enumerate(chosen[n_billing:], 1):
        acct = f"P{900000 + i}"
        text = [acct, variant_name(rng, c["name_ar"]), c["phone"], c["address_ar"]]
        # UTF-8 bytes read as Windows-1256, then saved again as UTF-8: the classic double decoding
        part_rows.append([t.encode("utf-8").decode("cp1256") for t in text])
        truth.append([acct, c["customer_id"]])
    write_csv(out / "billing_partner.csv", ["account_no", "customer_name", "mobile", "address"], part_rows)
    return truth


def write_dates_files(world, out: Path, rng_seed):
    """Legacy billing dates in Umm al-Qura Hijri, and delivery scans in UTC (Lab 4.3)."""
    rng = random.Random(rng_seed)
    delivered = {a["shipment_id"]: a["attempted_at"] for a in world["attempts"] if a["outcome"] == "delivered"}
    ships = [s for s in world["shipments"] if s["shipment_id"] in delivered]
    sample = rng.sample(ships, min(3000, len(ships)))
    sample.sort(key=lambda s: s["shipment_id"])
    rows, planted = [], {"invalid_hijri": []}
    for s in sample:
        h = Gregorian(s["created_at"].year, s["created_at"].month, s["created_at"].day).to_hijri()
        rows.append([s["shipment_id"], f"{h.year}/{h.month:02d}/{h.day:02d}", f"{s['fee_sar']:.2f}"])
    # three days that do not exist: the 30th of a 29-day Umm al-Qura month, typed by hand
    for r in rows[17::301]:
        y, m, _ = (int(x) for x in r[1].split("/"))
        if Hijri(y, m, 1).month_length() == 29 and len(planted["invalid_hijri"]) < 3:
            r[1] = f"{y}/{m:02d}/30"
            planted["invalid_hijri"].append(r[0])
    write_csv(out / "billing_dates.csv", ["shipment_id", "invoice_date_hijri", "amount_sar"], rows)

    scans = []
    for s in sample:
        local = delivered[s["shipment_id"]]
        utc = local - timedelta(hours=3)
        scans.append([s["shipment_id"], "delivered", utc.strftime("%Y-%m-%dT%H:%M:%SZ"), ts(local)])
    write_csv(out / "scan_events.csv", ["shipment_id", "event", "event_time_utc", "warehouse_time_local"], scans)
    return planted


def write_daily_batches(world, out: Path, day0: date, rng_seed):
    """Three daily files: one good, one with row defects, one with a missing column (Lab 4.4)."""
    rng = random.Random(rng_seed)
    header = ["shipment_id", "customer_id", "dest_hub", "route_id", "created_at", "service", "promised_date",
              "weight_kg", "fee_sar", "payment", "cod_amount_sar", "status"]
    custs = world["customers"]
    days = [day0 + timedelta(days=i) for i in range(3)]
    planted = {}
    for k, day in enumerate(days):
        rows = []
        for seq in range(1, 181):
            hub = rng.choice(HUBS)[0]
            service, _, dp, base = w_choice(rng, [((s[0], s[1], s[2], s[3]), s[1]) for s in SERVICES])
            created = datetime.combine(day, datetime.min.time()) + timedelta(minutes=rng.randint(420, 1320))
            weight = round(min(30.0, math.exp(rng.gauss(0.6, 0.8))), 2)
            pay = "cod" if rng.random() < 0.4 else "prepaid"
            rows.append([f"MX{day:%y%m%d}{seq:04d}", rng.choice(custs)["customer_id"], hub, f"{hub}-R{rng.randint(1, 6)}",
                         ts(created), service, (created.date() + timedelta(days=dp)).isoformat() if dp else "",
                         f"{weight:.2f}", f"{base + 1.5 * weight:.2f}", pay,
                         f"{rng.uniform(40, 900):.2f}" if pay == "cod" else "", "created"])
        if k == 1:
            defects = []
            for i in (11, 57, 140):
                rows[i][7] = rows[i][7] + "kg"; defects.append(("weight_kg not a number", rows[i][0]))
            rows[90][8] = "free"; defects.append(("fee_sar not a number", rows[90][0]))
            for i in (23, 101):
                rows[i][4] = rows[i][4].replace(f"{day.year}", "2062", 1); defects.append(("created_at outside the batch day", rows[i][0]))
            rows[66][6] = (day - timedelta(days=2)).isoformat(); defects.append(("promised_date before created_at", rows[66][0]))
            rows[120][7] = "95.00"; defects.append(("weight_kg above 70", rows[120][0]))
            rows[33][2] = "H09"; rows[33][3] = "H09-R1"; defects.append(("dest_hub not a known hub", rows[33][0]))
            rows[150][11] = "creatd"; defects.append(("status not in the allowed set", rows[150][0]))
            for i in (5, 77, 130, 171):
                dup = list(rows[i]); rows.append(dup); defects.append(("shipment_id repeated", rows[i][0]))
            planted["defective"] = defects
        if k == 2:
            header2 = [h for h in header if h != "fee_sar"]
            rows = [[v for h, v in zip(header, r) if h != "fee_sar"] for r in rows]
            write_csv(out / f"shipments_{day.isoformat()}.csv", header2, rows)
            continue
        write_csv(out / f"shipments_{day.isoformat()}.csv", header, rows)
    return planted


# --------------------------------------------------------------------------------------------- main


def course(force: bool = False):
    data = LABS / "data"
    if (data / "db" / "shipments.csv").exists() and not force:
        print("data/ exists; pass --force to write it again")
        return
    world = build_world(seed=104, start=date(2026, 8, 1), end=date(2026, 10, 31), n_customers=4000, daily=200)
    tie = plant_route_tie(world)
    write_db(world, data / "db")
    months = [(2026, 8), (2026, 9), (2026, 10)]
    planted = write_raw_exports(world, data / "raw" / "exports", months)
    write_kpi_sheet(world, data / "raw", months)
    truth = write_text_files(world, data / "raw" / "text")
    dates = write_dates_files(world, data / "raw" / "dates", 1041)
    daily = write_daily_batches(world, data / "raw" / "daily", date(2026, 11, 1), 1042)
    (data / "reference").mkdir(parents=True, exist_ok=True)
    write_csv(data / "reference" / "billing_truth.csv", ["account_no", "customer_id"], truth)
    manifest = dict(seed=104, tie_routes=list(tie), exports=planted, invalid_hijri=dates["invalid_hijri"],
                    daily_defects=daily["defective"], shipments=len(world["shipments"]),
                    attempts=len(world["attempts"]))
    (data / "reference" / "planted.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n",
                                                     encoding="utf-8")
    print(f"wrote data/: {len(world['shipments']):,} shipments, {len(world['attempts']):,} attempts")


def capstone(seed: int, month: str, out: Path):
    y, m = (int(x) for x in month.split("-"))
    start = date(y, m, 1)
    end = date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)
    world = build_world(seed=seed, start=start, end=end, n_customers=3000, daily=180)
    write_db(world, out / "db")
    write_raw_exports(world, out / "exports", [(y, m)])
    write_text_files(world, out / "text", n_billing=800, n_partner=150)
    write_dates_files(world, out / "dates", seed + 1)
    write_daily_batches(world, out / "daily", end + timedelta(days=1), seed + 2)
    print(f"wrote {out.name}/: {len(world['shipments']):,} shipments for {month} (seed {seed})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="write data/ again")
    ap.add_argument("--capstone", action="store_true", help="write a capstone extract instead of the course data")
    ap.add_argument("--seed", type=int, default=2027)
    ap.add_argument("--month", default="2026-11")
    ap.add_argument("--out", default="capstone/raw")
    a = ap.parse_args()
    if a.capstone:
        capstone(a.seed, a.month, LABS / a.out)
    else:
        course(a.force)
