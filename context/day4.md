---
course: "SQL and Data Wrangling"
code: "FN-104"
version: "2027.6.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fn-104/slides/day4.html"
---

# SQL and Data Wrangling

## Day 4: Formats, text and validation

#### [day4#title] Formats, text and validation

*SDAIA Academy · SQL and Data Wrangling*

Day 4

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FN-104

#### [day4#review-day-3] The cleaning log that does not add up

*Review of Day 3*

**Question:** A cleaning log reads: 17,615 rows in, 382 exact copies dropped, 246 key duplicates dropped, 16,990 rows out. What do you do before anyone uses the table?

- A. Accept it: three rows in seventeen thousand is noise
- B. Run the duplicate rule a second time
- C. Find the three rows the log does not account for
- D. Change the log to 16,987 rows out

#### [day4#agenda] Formats, text and validation

*Today*

- **Session 1 · Choosing a file format**: Delimited, JSON Lines and columnar files differ in size, speed, the types they keep and who can read them
- **Session 2 · Arabic names as matching keys**: Correct text still fails an equality test: find the character that differs, build normalised keys beside the written values, and join on name and phone, accepting exactly one candidate
- **Session 3 · Dates and time zones**: Convert every date and time to one standard: Gregorian dates and times with their offset
- **Session 4 · Checks that stop a bad batch**: Declare what a good batch looks like, then reject the batch or quarantine rows, always with a reason

### Session 1: Choosing a file format

#### [day4#s1] Choosing a file format

*Session 1*

- Write one table in three formats
- Measure size, read time and types kept
- Recommend a format for a given use

Course map: Day 4 of 4, session 1 of 4

#### [day4#three-uses] One table, three destinations: a partner, an archive, a feed

*The integration engineer's question*

- **A partner.** Tools unknown. Must open the file without asking which library it needs.
- **The monthly archive.** Read many times, by analysts, for months. Size and speed matter; types must survive.
- **An event feed.** Records arrive one at a time and are appended. Each must be complete on its own.

The table is Day 3's 16,987 clean shipments. Today's lab writes it three ways and measures.

#### [day4#three-formats] Text by rows, records by lines, or typed columns

*What each format stores*

> **Recap.** JSON Lines is a text file with one JSON (JavaScript Object Notation) record per line, as event logs are written.

| Format | Layout | Types stored | Defined by |
| --- | --- | --- | --- |
| CSV | rows of text fields | none | RFC 4180 |
| JSON Lines | one JSON object per line | string, number, true/false, null | jsonlines.org |
| Parquet | columnar: each column's values stored together; compressed | every column's type, in the file | Apache Parquet |

JSON has no date type: a timestamp travels as text, and the reader must guess or be told.

#### [day4#format-measures] The same table in three formats, measured

*Size, speed and types*

| Format | Size | Read, best of 7 | Types kept |
| --- | --- | --- | --- |
| CSV | 2,017.6 KB | 7.6 ms | 3 of 5 |
| JSON Lines | 4,995.1 KB | 101.8 ms | 4 of 5 |
| Parquet | 600.6 KB | 12.3 ms | 5 of 5 |

Parquet is a third the size of CSV and keeps all five types. CSV lost the phone's leading 0 and the timestamp type. JSON Lines lost the phone. In this run CSV read fastest: the table is small. On another machine Parquet may win.

#### [day4#codecs] One Parquet file, written four ways

*Compression*

The method a file is compressed with is its codec.

| Item | Value |
| --- | --- |
| no compression | 926.7 KB |
| snappy (the default) | 600.6 KB |
| gzip | 478.6 KB |
| zstd | 474.7 KB |

Most of the saving is the column layout: even uncompressed, Parquet is less than half the CSV's 2,017.6 KB.

#### [day4#columns-read] A query that needs two columns reads two: 7% of the Parquet file

*Reading part of a file*

| Question: fees by hub | Bytes read |
| --- | --- |
| Parquet, columns `hub_id` and `fee_sar` | 42.1 KB |
| Parquet, all 13 columns | 594.0 KB |
| CSV, any question | 2,017.6 KB, every byte parsed |

Most analysis questions touch a few columns. A columnar file lets the reader skip the rest.

#### [day4#recommend] Choose by the reader, not by habit

*The recommendation*

| Use | Format | Because |
| --- | --- | --- |
| a partner whose tools are unknown | CSV + a data dictionary | every tool reads it; the dictionary lists each column's type and meaning |
| the monthly archive and analysis | Parquet | smallest, fast, and the types travel in the file |
| an event feed or API log | JSON Lines | each line is a complete record; appendable |

> **What goes wrong.** A CSV sent without a dictionary: the partner reads phones as numbers, and the leading 0 is gone before anyone notices.

#### [day4#checkpoint-1] Which format for the archive?

*Checkpoint*

**Question:** Analysts will read each month's shipments many times, usually a few columns at a time, and need the timestamps as timestamps. Which format do you archive in?

- A. Parquet
- B. CSV
- C. JSON Lines
- D. An Excel workbook

#### [day4#lab-4-1] Three formats, measured

Lab 4.1 · 25 min

Write the clean shipment table as CSV, JSON Lines and Parquet, measure size on disk and read time, check which types survive a round trip, and recommend a format for each use.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_1_file_formats.ipynb)

- [ ] Write the table three ways (5 min)
- [ ] Size on disk (4 min)
- [ ] Read time, best of several runs (6 min)
- [ ] Which types survive the round trip (6 min)
- [ ] A recommended format for each use (4 min)
- [ ] ✱ Stretch: Compression codecs of the columnar file

### Session 2: Arabic names as matching keys

#### [day4#s2] Arabic names as matching keys

*Session 2*

- Explain from their characters why two spellings of one name are not equal in SQL or a dataframe
- Normalise Arabic letters, marks, elongation and digits into keys kept beside the written values
- Join on the keys in SQL, accept exactly one candidate per account and check the matches

Course map: Day 4 of 4, session 2 of 4

#### [day4#recall-decoding] The files are already read correctly: the problem today starts after that

*Text that is already correct*

> **Recap.** A file stores text as bytes; its encoding, such as UTF-8 or Windows-1256, says how. Decoding reads them back; the wrong encoding garbles the text.

| File | As it arrives | Read with |
| --- | --- | --- |
| CRM customers | UTF-8 | `encoding="utf-8"` |
| legacy billing export | Windows-1256 | `encoding="cp1256"` |
| partner billing file | UTF-8, decoded twice | `s.encode("cp1256").decode("utf-8")` |

Lab 4.2's first cell does all three. The names are now correct Arabic text, and most still do not match.

#### [day4#exact-text] How many billing accounts does exact text link to the CRM?

*Names as they were written*

- **1,800** billing accounts, legacy and partner
- **630** equal to a CRM name and phone, character for character: 35.0%
- **1,170** fail, though the truth file puts every account's customer in the CRM

SQL's `=` and a pandas merge compare text character by character. One different character makes a different name.

#### [day4#code-points] Two names that look alike differ in one character

*Look at the characters*

|  | Name | First character |
| --- | --- | --- |
| billing, account B700006 | افلان فلان الفلاني | `U+0627` ARABIC LETTER ALEF |
| CRM, the same customer | إفلان فلان الفلاني | `U+0625` ALEF WITH HAMZA BELOW |

Unicode, the standard for the characters of every script, gives each character a number: its code point, written U+ and at least four hexadecimal digits.

```python
# file: python
[f"U+{ord(ch):04X}" for ch in name]
```

> **Method.** Print the code points of a near miss. The first difference names the rule you need.

#### [day4#letter-variants] Arabic names vary in ways a computer sees as different text

*One name, many spellings*

| Variant | Example | Rule |
| --- | --- | --- |
| diacritics (marks) | عَلَّان · علان | remove Unicode category Mn |
| tatweel | فـلان · فلان | remove U+0640 |
| alef forms | إفلان · افلان | أ إ آ ٱ become ا |
| ya and ta marbuta | فلانة · فلانه | ى becomes ي, and ة becomes ه |
| a split compound | عبد الفلان · عبدالفلان | join عبد to the next word |
| digits | ٠٥٥١٢٣٤٥٦٧ · 0551234567 | Arabic-Indic to Western; +966 to 0 |

#### [day4#match-rates] Each rule raises the match rate, and none makes a wrong match

*One rule at a time*

| Item | Value |
| --- | --- |
| no rule | 35.0% |
| + phone | 61.9% |
| + spaces, diacritics | 71.2% |
| + tatweel | 81.8% |
| + alef | 91.8% |
| + ya_ta, abd | 98.9% |

1,800 billing accounts; every match checked against the truth file.

#### [day4#key-not-value] The rules make a matching key, a normalised copy; the name stays as written

*Where the rules go*

```python
# file: Lab 4.2 · match
billing["name_key"]  = billing.customer_name.map(norm_name)
billing["phone_key"] = billing.mobile.map(norm_phone)
crm["name_key"]      = crm.name_ar.map(norm_name)
crm["phone_key"]     = crm.phone.map(norm_phone)
pairs = billing.merge(crm, on=["name_key", "phone_key"])
```

> **What goes wrong.** Writing the key over the name: a letter is lost for good, and the customer's letter arrives addressed as فلانه.

#### [day4#name-not-a-key] A name alone is not a key: 4,000 customers share 65 name keys

*Day 1's keys, again*

- **897,532** rows from a join on the name key alone, for 1,800 accounts
- **1,780** accounts with exactly one candidate on name and phone

> **What goes wrong.** Matching on the name only: each account fans out to hundreds of customers, as on Day 1.

#### [day4#keys-in-sql] Store the keys as columns; then SQL joins them like any other key

*In SQL*

```sql
-- file: Lab 4.2 · step 5
SELECT b.account_no
FROM billing_k AS b
JOIN crm_k AS c USING (name_key, phone_key)
GROUP BY b.account_no
HAVING count(*) = 1;      -- 1,780 accounts
```

- Normalise once, when the data is loaded, not inside every query
- Use the same function on both sides, or the keys never compare

#### [day4#checkpoint-2] A rule that raised the match rate

*Checkpoint*

**Question:** A colleague adds a rule that removes every space from names. The match rate rises from 98.9% to 99.6%. What must you check before keeping the rule?

- A. Nothing: the rate went up
- B. That the rule runs fast on the whole file
- C. That the CRM has no spaces in its names
- D. That the new matches are the right customers

#### [day4#lab-4-2] Names that match

Lab 4.2 · 25 min

Count the billing accounts that match the CRM on exact text, find the character behind a near miss, normalise names and phones rule by rule, measure the match rate against the truth after each rule, and join on the keys in SQL with exactly one candidate per account.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_2_arabic_text.ipynb)

- [ ] Load the three files with the readers given (3 min)
- [ ] Exact text, and the characters of a near miss (5 min)
- [ ] A normalisation function, rule by rule (7 min)
- [ ] Match rates after each rule, checked against the truth (6 min)
- [ ] Keys as columns, joined in SQL (4 min)
- [ ] ✱ Stretch: Read the records that still do not match

### Session 3: Dates and time zones

#### [day4#s3] Dates and time zones

*Session 3*

- Convert Umm al-Qura Hijri dates to Gregorian and catch impossible ones
- Convert UTC timestamps to Saudi time with a time zone database
- Find the records whose day changes with the conversion

Course map: Day 4 of 4, session 3 of 4

#### [day4#umm-al-qura] The Umm al-Qura calendar is a table, not a formula

*Another calendar*

- Saudi Arabia's official Hijri calendar; months have 29 or 30 days
- The lengths come from **published tables**; an arithmetic Hijri calendar can differ by a day
- So a date such as **1448/03/30** can be impossible: that month has 29 days

```python
# file: python
from hijridate import Hijri
Hijri(1448, 2, 18).to_gregorian()
# 2026-08-01
Hijri(1448, 3, 1).month_length()
# 29
```

#### [day4#three-clocks] Three systems, three ways of writing the same moment

*Another clock*

| System | Writes | Means |
| --- | --- | --- |
| billing | 1448/02/18 | a Hijri date, no time |
| tracking app | 2026-08-02T16:56:11Z | UTC (Coordinated Universal Time), the world's reference clock: the Z says so |
| warehouse | 2026-08-02 19:56:11 | Saudi time, but nothing in the text says so |

A time's distance from UTC, such as plus three hours, is its offset. A time written without one is only correct inside the system that wrote it.

#### [day4#tz-database] Parse as UTC, convert to Saudi time, then take the day

*The method*

```python
# file: Lab 4.3 · to_saudi
utc = pd.to_datetime(scans.event_time_utc,
                     format="%Y-%m-%dT%H:%M:%SZ", utc=True)
saudi = utc.dt.tz_convert("Asia/Riyadh")
delivered_day = saudi.dt.date
```

- A time zone is a named region and its offset rules. Saudi time is UTC+03:00 all year, but write the zone (`Asia/Riyadh`), not "+3": the zone carries its rules
- Store and send ISO 8601, the international form for dates and times, with the offset: 2026-08-02T19:56:11+03:00

#### [day4#day-changed] Delivery days in UTC and in Saudi time

*Which day a delivery counts on*

- **58** of 2,558 promised shipments change day
- **13** of them change on-time status
- **0.5 pt** on-time rate overstated by the UTC day: 89.3% against 88.8%

58 deliveries land on the previous day in UTC, and 13 change on-time status. A delivery in the three hours after midnight, Saudi time, is the evening before in UTC: the UTC report looks better than the truth.

#### [day4#checkpoint-3] Which day was it delivered?

*Checkpoint*

**Question:** The tracking app records a delivery scan as 2026-10-04T22:30:00Z. The promise was 4 October. For the on-time report, which uses Saudi time, when was it delivered, and was it on time?

- A. 4 October, on time
- B. 5 October, late
- C. 4 October, three hours before the scan, on time
- D. It cannot be told without the warehouse time

#### [day4#lab-4-3] One calendar, one clock

Lab 4.3 · 25 min

Convert the billing file's Umm al-Qura dates to Gregorian and quarantine the impossible ones, convert UTC scan times to Saudi time, and find the shipments whose delivery day changed and what that does to on-time delivery.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_3_dates_time_zones.ipynb)

- [ ] Convert the Hijri invoice dates (7 min)
- [ ] Compare them with the shipment dates (4 min)
- [ ] Convert UTC scans to Saudi time (5 min)
- [ ] Shipments whose day changed, and on-time delivery (9 min)
- [ ] ✱ Stretch: Write every timestamp as ISO 8601 with its offset

### Session 4: Checks that stop a bad batch

#### [day4#s4] Checks that stop a bad batch

*Session 4*

- Declare a schema with type, range, set, key and reference rules
- Run it lazily and report every failing rule
- Decide between rejecting a load and quarantining rows

Course map: Day 4 of 4, session 4 of 4

#### [day4#daily-batch] A daily file arrives; once loaded, a bad row is in every report

*Every morning*

- **1 November.** 180 rows, all good.
- **2 November.** 184 rows: weights written "0.54kg", a fee "free", a year 2062, a hub H09, a status "creatd", repeated ids.
- **3 November.** 180 rows, no fee column.

Each defect is plausible in a real export. None of them makes a CSV reader fail.

#### [day4#five-kinds] A good batch passes five kinds of rule, each named by its failure

*What a good batch is*

| Kind | Rule for the daily file |
| --- | --- |
| structure | exactly the twelve columns |
| type | weight, fee, dates and times parse |
| range | weight above 0, at most 70 kg; created within the batch day; promised not before created |
| set | service, payment and status from fixed lists; hub a known hub |
| key | shipment_id in the MX form and not repeated |

#### [day4#pandera] A schema is a list of rules a program can run

*Declared, not coded*

```python
# file: Lab 4.4 · make_schema (part)
pa.DataFrameSchema({
    "dest_hub":  pa.Column(str, pa.Check.isin(HUBS,
                     error="dest_hub not a known hub")),
    "weight_kg": pa.Column(float, [
        pa.Check.gt(0,  error="weight_kg not above 0"),
        pa.Check.le(70, error="weight_kg above 70")], nullable=True),
    ...
}, checks=[pa.Check(no_repeated_id, name="shipment_id repeated")],
   strict=True, coerce=True)
```

`strict=True` rejects a missing or extra column; `error=` is what the report shows.

#### [day4#parse-first] Read as text, parse with a rule, then check ranges on what parsed

*The order of checks*

1. **1 · Read as text** no guessing; "0.54kg" stays as written
2. **2 · Parse** a value that does not parse is a type failure, with its rule
3. **3 · Validate** ranges, sets and keys on the typed values

> **Takeaway.** Each defect gets one reason: "0.54kg" is "not a number", not also "above 70".

#### [day4#lazy-report] One run reports all eight failing rules on 2 November

*Every failure in one report*

| Rule | Rows | Rule | Rows |
| --- | --- | --- | --- |
| shipment_id repeated | 8 | dest_hub not a known hub | 1 |
| weight_kg not a number | 3 | fee_sar not a number | 1 |
| created_at outside the batch day | 2 | status not in the allowed set | 1 |
| promised_date before created_at | 2 | weight_kg above 70 | 1 |

Without `lazy=True` the run stops at the first rule, and the producer fixes one problem a day.

#### [day4#reject-or-quarantine] Reject the file when the file is wrong; hold back rows when only rows are

*The decision*

- **Reject the batch.** A structure rule fails, or more than 10% of rows fail. Load nothing; tell the producer why. **3 November: no fee_sar column.**
- **Quarantine rows.** Load the good rows; hold the failing ones apart with their reasons, for the producer: a quarantine. **2 November: 18 of 184 rows held, 166 loaded.**

> **What goes wrong.** Choosing the line after seeing the batch. 18 of 184 is 9.8%, just under 10%: write the rule first, so the same file always gets the same verdict.

#### [day4#checkpoint-4] Quarantine or reject?

*Checkpoint*

**Question:** The 3 November file has 180 rows and every value in it passes its rule, but the fee_sar column is missing. What does the load do?

- A. Load it with fee_sar empty for every row
- B. Quarantine all 180 rows
- C. Reject the batch and tell the producer the column is missing
- D. Fill fee_sar from the average fee

#### [day4#lab-4-4] The batch that does not load

Lab 4.4 · 25 min

Declare a schema with type, range, key and reference rules, run it on a good and a defective daily file, report each failing rule, quarantine the failing rows with a reason, and reject the batch whose structure is wrong.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/fn-104/blob/main/labs/D4_4_batch_checks.ipynb)

- [ ] Declare the schema (8 min)
- [ ] Run it on the good file (3 min)
- [ ] Run it on the defective file and report each rule (6 min)
- [ ] Quarantine rows or reject the batch (8 min)
- [ ] ✱ Stretch: The same rules as plain assertions

#### [day4#wrap-up] Three things to keep

*Day 4 · wrap-up*

- **Choose a format by its reader.** Parquet for analysis, CSV with a dictionary for partners, JSON Lines for feeds; measure before you claim.
- **Keys, calendars, clocks.** Match on normalised keys with one candidate; convert Hijri with the official tables and UTC with the zone.
- **Stop a bad batch at the door.** Declared rules, every failure in one report, and a reject-or-quarantine decision written before the batch arrives.

#### [day4#next] The November operations brief, and its live rerun

*Capstone · the brief*

- `uv run python courier_data.py --capstone` writes a new extract: other customers, other volumes, other defects
- Scripts that rebuild every table from the raw files: a pipeline the integration engineer can rerun
- Ten questions for the head of network operations, a data dictionary with NDMO classification levels, a cleaning log, the validation report
- Customer ids pseudonymised, replaced by codes only the team can link back, in every published table
- Ten minutes of live rerun on a batch the assessor brings, then five minutes of questions
