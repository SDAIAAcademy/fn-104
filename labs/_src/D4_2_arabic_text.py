# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "duckdb>=1.4"]
# ///
# %% [markdown]
# # Lab 4.2 · Names that match
#
# Day 4 · Session 2 (Arabic names as matching keys) · 25 min. Billing wants to link each of its accounts to one CRM
# customer by name and mobile number. The files are already read correctly: the first cell reads the legacy export
# in its code page and undoes the partner file's double decoding, as FN-101 taught. The text is right, and still it
# does not match. You find out why from the characters, build normalised keys beside the written values, measure the
# match rate rule by rule, and join on the keys in SQL, accepting an account only when exactly one customer fits.
#
# **AI-tutor.** An assistant may explain a Unicode character or a pandas call; the rules and the table are yours.
#
# **Reference state.** `data/raw/text/customers_crm.csv` (UTF-8), `billing_legacy.csv` (Windows-1256),
# `billing_partner.csv` (UTF-8, decoded twice); `data/reference/billing_truth.csv` says which customer each account
# really is, for the check.
#
# **Tasks**
# - [ ] 1 · Load the three files with the readers given (3')
# - [ ] 2 · Exact text, and the characters of a near miss (5')
# - [ ] 3 · A normalisation function, rule by rule (7')
# - [ ] 4 · Match rates after each rule, checked against the truth (6')
# - [ ] 5 · Keys as columns, joined in SQL (4')
# - [ ] ✱ Stretch · Read the records that still do not match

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

import re
import unicodedata
import duckdb
import pandas as pd
import courier as M

TEXT = M.RAW / "text"
crm = pd.read_csv(TEXT / "customers_crm.csv", dtype=str, encoding="utf-8")
truth = pd.read_csv(M.REF / "billing_truth.csv", dtype=str)


def read_billing() -> pd.DataFrame:
    """Both billing files as text, read as in FN-101: the legacy export with its code page named,
    and the partner file repaired by undoing the wrong decode (encode back to cp1256, decode as UTF-8)."""
    legacy = pd.read_csv(TEXT / "billing_legacy.csv", dtype=str, encoding="cp1256")
    partner = pd.read_csv(TEXT / "billing_partner.csv", dtype=str, encoding="utf-8")

    def undo(s: str) -> str:
        try:
            return s.encode("cp1256").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return s

    return pd.concat([legacy, partner.map(undo)], ignore_index=True)


# %% [markdown]
# ## 1 · Load the three files with the readers given (3')
#
# Run the cell and read the first rows of each table. Before you go on, say the grain of each table in one sentence
# (Day 1): what does one row of `billing` mean, and one row of `crm`?

# %%
billing = read_billing()
print(billing.head(3).to_string(index=False))
print(crm.head(3).to_string(index=False))
M.check(len(billing) == 1800 and billing.customer_name.str.contains("[؀-ۿ]", regex=True).all(),
        f"{len(billing):,} billing accounts and {len(crm):,} CRM customers, every name in Arabic letters")

# %% [markdown]
# ## 2 · Exact text, and the characters of a near miss (5')
#
# SQL's `=` and a pandas merge call two texts equal only when every character is the same. Count the accounts whose
# name and mobile equal a CRM customer's name and phone exactly. Then take one account that the truth file links to a
# customer whose name looks almost the same, and find the first character where the two names differ.
#
# ✏️ **Exercise** · Write `first_difference(a, b)`: the position of the first character that differs, and that
# character in each text written as its code point and Unicode name, e.g. `U+0625 ARABIC LETTER ALEF WITH HAMZA BELOW`.

# %%
exact = billing.merge(crm, left_on=["customer_name", "mobile"], right_on=["name_ar", "phone"])
print(f"exact matches: {exact.account_no.nunique():,} of {len(billing):,}")


def first_difference(a: str, b: str):
    # BEGIN SOLUTION
    def cp(ch):
        return f"U+{ord(ch):04X} {unicodedata.name(ch, '?')}"
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i, cp(x), cp(y)
    i = min(len(a), len(b))
    return i, cp(a[i]) if i < len(a) else "end of text", cp(b[i]) if i < len(b) else "end of text"
    # END SOLUTION


# %%
pair = (billing.merge(truth, on="account_no").merge(crm[["customer_id", "name_ar"]], on="customer_id")
        .query("account_no == 'B700006'").iloc[0])
print("billing:", pair.customer_name, "| CRM:", pair.name_ar)
try:
    pos, in_billing, in_crm = first_difference(pair.customer_name, pair.name_ar)
    print(f"position {pos}: billing has {in_billing}; CRM has {in_crm}")
    ok = (pos, in_crm) == (0, "U+0625 ARABIC LETTER ALEF WITH HAMZA BELOW")
except NotImplementedError:
    ok = False
M.check(exact.account_no.nunique() == M.reference("d4_2_keys")["exact"] and ok,
        "630 exact matches, and the near miss differs in its first character: a hamza below the alef")

# %% [markdown]
# 🔍 Try `first_difference` on two more pairs, e.g. accounts `B700005` and `B700011`. Which rule would each need?

# %% [markdown]
# ## 3 · A normalisation function, rule by rule (7')
#
# | Rule | What it does | Example |
# |---|---|---|
# | `spaces` | trim, one space between words | `"  فلانة  فلان"` → `"فلانة فلان"` |
# | `diacritics` | remove the marks (Unicode category Mn): fatha, shadda, sukun … | `عَلَّان` → `علان` |
# | `tatweel` | remove the elongation mark U+0640 | `فـلان` → `فلان` |
# | `alef` | أ إ آ ٱ → ا | `إفلان` → `افلان` |
# | `ya_ta` | ى → ي, ة → ه | `فلانة` → `فلانه` |
# | `abd` | join "عبد" to the next word | `عبد الفلان` → `عبدالفلان` |
#
# And for phones: Arabic-Indic digits to Western digits, `+966` to `0`, digits only.
#
# ✏️ **Exercise** · Write `norm_name(s, rules)` applying the rules in that order, only those in `rules`, and
# `norm_phone(s)`.

# %%
RULES = ["spaces", "diacritics", "tatweel", "alef", "ya_ta", "abd"]


def norm_name(s: str, rules=RULES) -> str:
    # BEGIN SOLUTION
    if "spaces" in rules:
        s = " ".join(s.split())
    if "diacritics" in rules:
        s = "".join(ch for ch in unicodedata.normalize("NFC", s) if unicodedata.category(ch) != "Mn")
    if "tatweel" in rules:
        s = s.replace("ـ", "")
    if "alef" in rules:
        s = re.sub("[أإآٱ]", "ا", s)
    if "ya_ta" in rules:
        s = s.replace("ى", "ي").replace("ة", "ه")
    if "abd" in rules:
        s = re.sub(r"\bعبد\s+", "عبد", s)
    return s
    # END SOLUTION


def norm_phone(s: str) -> str:
    # BEGIN SOLUTION
    s = s.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))
    s = re.sub(r"\D", "", s)
    return "0" + s[3:] if s.startswith("966") else s
    # END SOLUTION


# %%
tests = [("  فلانة  فلان", ["spaces"], "فلانة فلان"), ("عَلَّان", ["diacritics"], "علان"), ("فـلان", ["tatweel"], "فلان"),
         ("إفلان آفلانة", ["alef"], "افلان افلانة"), ("فلانة", ["ya_ta"], "فلانه"), ("عبد الفلان", ["abd"], "عبدالفلان")]
try:
    ok = all(norm_name(s, r) == want for s, r, want in tests)
    ok_phone = norm_phone("+966 55 123 4567") == "0551234567" and norm_phone("٠٥٥١٢٣٤٥٦٧") == "0551234567"
except NotImplementedError:
    ok = ok_phone = False
M.check(ok and ok_phone, "every rule passes its example; phones in three forms become one")

# %% [markdown]
# ## 4 · Match rates after each rule, checked against the truth (6')
#
# A billing account matches when exactly one CRM customer has the same name key and the same phone key. Measure the
# match rate with no rule, with the phone rule, and then adding each name rule in turn. Check the matches against
# the truth file: a rule that matches the wrong customer is worse than no match.
#
# ✏️ **Exercise** · Write `match(rules, phones)` returning `(matched, correct)`: the accounts with exactly one CRM
# match, and how many of them are the right customer.

# %%
def match(rules: list[str], phones: bool):
    # BEGIN SOLUTION
    b = billing.assign(n=billing.customer_name.map(lambda s: norm_name(s, rules)),
                       p=billing.mobile.map(norm_phone) if phones else billing.mobile)
    c = crm.assign(n=crm.name_ar.map(lambda s: norm_name(s, rules)),
                   p=crm.phone.map(norm_phone) if phones else crm.phone)
    j = b.merge(c[["customer_id", "n", "p"]], on=["n", "p"], how="inner")
    once = j.groupby("account_no").filter(lambda g: len(g) == 1)
    right = once.merge(truth, on="account_no", suffixes=("", "_true"))
    return len(once), int((right.customer_id == right.customer_id_true).sum())
    # END SOLUTION


# %%
steps = [("no rule", [], False), ("+ phone", [], True)]
for i in range(1, len(RULES) + 1):
    steps.append(("+ " + RULES[i - 1], RULES[:i], True))
rows = []
for label, rules, phones in steps:
    try:
        m, right = match(rules, phones)
    except NotImplementedError:
        m, right = M.reference("d4_2_rates")[label]
    rows.append((label, m, right, round(100 * m / len(billing), 1)))
rates = pd.DataFrame(rows, columns=["rules applied", "matched", "correct", "match_pct"])
print(rates.to_string(index=False))
rates.to_csv(M.lab_dir("D4_2") / "match_rates.csv", index=False)
M.check(rates.match_pct.iloc[0] < 40 and rates.match_pct.iloc[-1] > 95 and (rates.matched == rates.correct).all(),
        f"match rate from {rates.match_pct.iloc[0]}% to {rates.match_pct.iloc[-1]}%, and every match is the right customer")

# %% [markdown]
# 🔍 Which single rule adds the most matches? Why that one in this data?

# %% [markdown]
# ## 5 · Keys as columns, joined in SQL (4')
#
# Normalise once, when the data is loaded: each table gets a `name_key` and a `phone_key` column beside the name and
# phone as written. Then SQL joins on the keys like on any key of Day 1, and the cardinality rule is one `HAVING`.
#
# ✏️ **Exercise** · Write `sql_one_candidate(con)`: one SQL query over `billing_k` and `crm_k` that returns the number
# of accounts with exactly one CRM customer on both keys.

# %%
try:
    billing_k = billing.assign(name_key=billing.customer_name.map(norm_name), phone_key=billing.mobile.map(norm_phone))
    crm_k = crm.assign(name_key=crm.name_ar.map(norm_name), phone_key=crm.phone.map(norm_phone))
except NotImplementedError:  # step 3 not written yet: the keys that the reference rules give
    ref = M.reference("d4_2_key_columns")
    billing_k = billing.merge(ref[ref.side == "billing"].drop(columns="side").rename(columns={"id": "account_no"}),
                              on="account_no")
    crm_k = crm.merge(ref[ref.side == "crm"].drop(columns="side").rename(columns={"id": "customer_id"}),
                      on="customer_id")
con = duckdb.connect()
con.register("billing_k", billing_k)
con.register("crm_k", crm_k)


def sql_one_candidate(con) -> int:
    # BEGIN SOLUTION
    return con.execute("""
        SELECT count(*) FROM (
            SELECT b.account_no
            FROM billing_k AS b
            JOIN crm_k AS c USING (name_key, phone_key)
            GROUP BY b.account_no
            HAVING count(*) = 1)""").fetchone()[0]
    # END SOLUTION


# %%
keys = M.reference("d4_2_keys")
name_only = con.execute("SELECT count(*) FROM billing_k JOIN crm_k USING (name_key)").fetchone()[0]
print(f"a join on the name key alone returns {name_only:,} rows for {len(billing):,} accounts "
      f"({crm_k.name_key.nunique()} distinct name keys among {len(crm_k):,} customers)")
try:
    n = sql_one_candidate(con)
except NotImplementedError:
    n = keys["one_candidate"]
print(f"name and phone keys: {n:,} accounts with exactly one candidate")
M.check(n == keys["one_candidate"] == rates.matched.iloc[-1] and name_only == keys["name_only_rows"],
        "SQL and pandas agree on 1,780 accounts; the name alone fans out to hundreds of candidates per account")

# %% [markdown]
# ## ✱ Stretch · The records that still do not match

# %%
def unmatched() -> pd.DataFrame:
    # BEGIN SOLUTION
    b = billing.assign(n=billing.customer_name.map(norm_name), p=billing.mobile.map(norm_phone))
    c = crm.assign(n=crm.name_ar.map(norm_name), p=crm.phone.map(norm_phone))
    j = b.merge(c[["customer_id", "n", "p"]], on=["n", "p"], how="left", indicator=True)
    left = j[j["_merge"] == "left_only"].merge(truth, on="account_no", suffixes=("", "_true"))
    left = left.merge(crm[["customer_id", "name_ar"]], left_on="customer_id_true", right_on="customer_id",
                      suffixes=("", "_crm"))
    return left[["account_no", "customer_name", "name_ar"]]
    # END SOLUTION


try:
    print(unmatched().head(10).to_string(index=False))
except NotImplementedError:
    print("✱ Stretch not attempted")

# %% [markdown]
# ## Checkpoint
#
# 1. Two names look the same on screen, but `==` says `False`. How do you find out why?
#    <details><summary>Answer</summary>Compare them character by character and print the code point of the first
#    difference: a hamza on the alef, a second space, an elongation mark or a shadda. The difference names the rule you
#    need.</details>
# 2. Why not apply every normalisation rule to the stored names?
#    <details><summary>Answer</summary>The rules make a matching key; they also lose information (ة and ه are different
#    letters). Keep the original and store the key beside it.</details>
# 3. A rule raises the match rate. What else must you check?
#    <details><summary>Answer</summary>That the new matches are the right people: a rule that merges different customers
#    raises the rate and the error together.</details>
#
# **Carry forward.** `artifacts/D4_2/match_rates.csv`: the LO4 evidence, with the rules above.
