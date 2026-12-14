# Changes

## 2027.2.0 (2026-12-14)

Source: alignment of the learning paths (14 Dec 2026): one owner per topic, what later courses rely on, exam-style practice.

- Session re-aimed: Day 4 Session 2, "Encodings and Arabic text", is now "Arabic names as matching keys". Bytes and code pages are taught in FN-101 and recalled here on one slide; the session now finds the character that differs, builds normalised keys beside the written values and accepts exactly one candidate per account. Lab 4.2 "Names that match" rewritten to match (new steps on code points and on keys joined in SQL; new reference files `d4_2_keys.json` and `d4_2_key_columns.parquet`).
- Slides removed: `bytes-not-text`, `decoded-twice` (day 4). Slides added: `recall-decoding`, `exact-text`, `code-points`, `name-not-a-key`, `keys-in-sql` (day 4, session 2); `columns-read` (day 4, session 1: how much of a Parquet file a two-column query reads); `running-total` (day 2: the default window frame and ties).
- Outcomes: LO4 now names matching keys; Day 4 Session 3 (dates and time zones) is tagged LO3, the outcome that names dates.
- Practice bank: 20 exam-style items added (scenario, artifact and case items with figures, two "Choose TWO" items); `fn104-d4-encoding` and `fn104-d4-double-decode` removed (FN-101 owns them); `fn104-d3-day-first` now parses one value; wrong options of 18 older items lengthened and 6 reordered, so that the key is neither usually the longest option nor usually in one place.
- Case names (rule 6): the case organisation is now described, not named: "a parcel courier company (the case organisation)", then "the courier company" (Arabic «شركة توصيل طرود»). Its six real cities are coded labels City C1 to City C6, which keep the hubs' alphabetical order (hub H01 is City C5 North), and the 16 real districts in the customer and route data are D-01 to D-16. Times are "Saudi time"; the time-zone identifier `Asia/Riyadh` stays. The lab helpers were renamed after the description: `labs/courier.py` and `labs/courier_data.py`; the data was regenerated with seed 104 (every figure unchanged) and every notebook was run again. The case slide has the new id `courier-case`.
