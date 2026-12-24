# Changes

## 2027.7.3 (2026-12-24)

No outcome, slide id, lab, data or question changed.

- The follow-up task is due within two weeks. It had no deadline.
- Trainer notes: the Academy sends you the reference script and the reference queries before the course. The notes of the last content slide name its two presses.

## 2027.7.2 (2026-12-24)

No slide, lab, data, outcome or question changed.

- The audience line now opens with "Practitioners", the word the Academy uses for people who do, or are training to do, the hands-on work of a field. It said "Beginners". Who the course is for has not changed.

## 2027.7.1 (2026-12-22)

No outcome, slide, lab, data, checkpoint key or practice question changed.

- Corrected: the README still showed the wording of outcome LO4 from before version 2027.2.0. It now has the wording of the course page: matching keys kept beside the written values. Encoding repair belongs to FN-101.

## 2027.7.0 (2026-12-22)

No outcome, lab, data, checkpoint key or practice question changed.

- Passing needs 70% overall, with at least 60% on the capstone repository (it was 70% overall alone). The README and the rubric slide say so. The 60% is counted on the repository's own marks, not on the live rerun.
- Two slides whose internal names held real cities have new names: `city-c6-weeks` (day 2) and `city-c2-september` (day 3). Their content is the same. Nothing in the course linked to the old names; a saved address of one of these two slides no longer opens it.
- Trainer notes (the capstone's first slide and `twenty-questions`): the reference script and the reference queries are held by the programme office.

## 2027.6.0 (2026-12-20)

Source: the Director's decision of 20 Dec 2026: the public text promises only what the course has. No outcome, lab, data, checkpoint key or practice question changed.

- The supervised check without AI is removed from the README, the rubric slide and the notes of Day 1 and the capstone: the course holds no items for it. It had no time slot in the decks, so no day changes.
- Its 30% is shared among the other parts in proportion: the capstone repository counts 70% (was 50%) and the live rerun 30% (was 20%). The points inside the repository rubric stay.
- Passing needs 70% overall. The condition of 60% on the check went with the check.
- AI stays off for predictions and for the first attempt at each query lab.

## 2027.5.1 (2026-12-20)

Source: facts check of 20 Dec 2026, its last point. One stretch solution's query changed; no data, exercise text, checkpoint key or bank item changed.

- Lab 2.2, stretch solution: `range_avg()` computes the seven-day RANGE frame over all of City C6's days, then filters 6 to 14 October outside it. The dates were filtered before the window, so the averages for 6 and 8 to 11 October were too low (1.43 to 9.0). They are now 13.0, 9.71, 11.0, 10.29 and 10.0, equal to the averages on the spine.

## 2027.5.0 (2026-12-20)

Source: facts check of 20 Dec 2026: every figure compared with the labs' full runs and the data files. No data, lab computation, checkpoint key or bank key changed.

- Day 1: `lead-revenue` names City C5 South as the hub with the most riyals of inflation and no longer ties inflation to failure rates; its notes add that City C2 has the largest share (28%). Notes corrected: the HAVING example is Lab 1.4 q5 (`where-vs-having`), the untried in-transit shipments are from the last three days of October (`anti-join-untried`), and option D of `checkpoint-4` is an error in DuckDB.
- Day 2: the sample checker output on `twenty-questions` shows a question that has eight rows (Q05).
- Day 3: `raw-export` shows true rows of the August file. `defaults-guess`: by default pandas reads the weight as a decimal number, with n/a and empty made missing and -1 kept as a weight; it does not read it as text. `day-first`: a day above 12 stops a column read month first with an error, and does not move to another month. `two-kinds-of-duplicate`: of the 246 key duplicates, 232 are older and 14 have the same update time. `eager-and-lazy`: the timings are averages of five runs.
- Day 4 and capstone, notes: why the phone rule adds the most matches (`match-rates`); eight reruns take two hours before changeovers (`agenda`).
- Labs: the hint after step 3 of Lab 1.3 asks about riyals and share, and points to the fees. Lab 2.2, checkpoint 1: six rows after the gap, not seven. Lab 3.1, solution: the reason for the weight column. `courier_data.py` names the file that lists the planted problems.
- Bank: the stem and explanation of `fn104-d3-exact-vs-key` say that the update time is older or the same.

## 2027.4.0 (2026-12-20)

Source: check of every question in the speaker notes (20 Dec 2026): a question is asked only where nothing on screen gives its answer. What the course teaches is unchanged: no slide text, data, checkpoint key or bank item changed, and one reason in a lab solution is corrected.

- Day 4, `format-measures`: the notes now ask why CSV beat Parquet on speed before the last press, whose text gives the answer; they asked after it.
- Lab 4.1, solution: the reason for Parquet is "smallest, fast to read a few columns", not "smallest, fastest"; in the measurement on `format-measures` CSV reads the whole table faster (7.6 ms against 12.3 ms).

## 2027.3.0 (2026-12-16)

Source: the editorial pass of 15 Dec 2026 across the learning paths: each course stands alone, names each term where the room first needs it, and reveals ideas in speaking order. What the course teaches is unchanged.

- Refresher: new slide `course-assumes` (day 1, session 1) recalls the three ideas the pre-work practises: SQL's SELECT, FROM and WHERE; NULL; aggregates with GROUP BY. Recap callouts where a later slide assumes an idea: CSV (day 3 `raw-export`), JSON Lines (day 4 `three-formats`), text encodings (day 4 `recall-decoding`, which no longer sends the room to FN-101).
- Terms: 48 terms carry one `<dfn>` each, on the slide where the room first meets them, and are listed in course.json `terms`. Headings and kickers that used a term before its definition were rewritten, and kickers that named a lab step ("Measured in Lab 2.1") now name the idea.
- Reveals: 100 of 137 content slides now reveal in steps (1 before), and no slide with three or more points shows them all at once. Where the notes ask the room to predict, the result stays off screen until the press (for example day 3 `day-first`, day 4 `exact-text`, `name-not-a-key`, `reject-or-quarantine`).
- Course map: new slide `course-map` after the day 1 agenda.
- Order: day 4 `key-not-value` now comes before `name-not-a-key`, so the matching key is named before the name-only join.
- Review: the outer join is now introduced on day 3 `validated-join` before `checkpoint-3` uses it; seven stepped slides got headings that name the topic, with the result in the last press; `defaults-guess` no longer shows the month-first result that `day-first` asks the room to predict; the breadcrumb of `six-tables` is "The tables"; the definitions of join, cross join, code point and columnar are stated in general.
- Labs: Lab 4.2's introduction (now "with its encoding named") and the docstring of `read_billing` no longer refer to FN-101; exercise 5 of the pre-work says what a DataFrame is. No code, data, solution, answer key or checkpoint changed.

## 2027.2.0 (2026-12-14)

Source: alignment of the learning paths (14 Dec 2026): one owner per topic, what later courses rely on, exam-style practice.

- Session re-aimed: Day 4 Session 2, "Encodings and Arabic text", is now "Arabic names as matching keys". Bytes and code pages are taught in FN-101 and recalled here on one slide; the session now finds the character that differs, builds normalised keys beside the written values and accepts exactly one candidate per account. Lab 4.2 "Names that match" rewritten to match (new steps on code points and on keys joined in SQL; new reference files `d4_2_keys.json` and `d4_2_key_columns.parquet`).
- Slides removed: `bytes-not-text`, `decoded-twice` (day 4). Slides added: `recall-decoding`, `exact-text`, `code-points`, `name-not-a-key`, `keys-in-sql` (day 4, session 2); `columns-read` (day 4, session 1: how much of a Parquet file a two-column query reads); `running-total` (day 2: the default window frame and ties).
- Review: `exact-text` (day 4) said 1,780 accounts are in the CRM by the truth file; the truth file links all 1,800, so the third figure is now the 1,170 accounts that fail exact text, and the notes say that 1,780 is what the seven rules reach.
- Outcomes: LO4 now names matching keys; Day 4 Session 3 (dates and time zones) is tagged LO3, the outcome that names dates.
- Practice bank: 20 exam-style items added (scenario, artifact and case items with figures, two "Choose TWO" items); `fn104-d4-encoding` and `fn104-d4-double-decode` removed (FN-101 owns them); `fn104-d3-day-first` now parses one value; wrong options of 18 older items lengthened and 6 reordered, so that the key is neither usually the longest option nor usually in one place.
- Case names (rule 6): the case organisation is now described, not named: "a parcel courier company (the case organisation)", then "the courier company" (Arabic «شركة توصيل طرود»). Its six real cities are coded labels City C1 to City C6, which keep the hubs' alphabetical order (hub H01 is City C5 North), and the 16 real districts in the customer and route data are D-01 to D-16. Times are "Saudi time"; the time-zone identifier `Asia/Riyadh` stays. The lab helpers were renamed after the description: `labs/courier.py` and `labs/courier_data.py`; the data was regenerated with seed 104 (every figure unchanged) and every notebook was run again. The case slide has the new id `courier-case`.
