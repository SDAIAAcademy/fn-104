# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 4.2 · Names that match
#
# Day 4 · Session 2 (Encodings and Arabic text) · 25 min. Billing wants to link its accounts to CRM customers by
# name and mobile number. The integration engineer exports the legacy billing system in a Windows Arabic code page; a partner
# sends a file that someone opened in the wrong encoding and saved again. You read both correctly, normalise Arabic
# names and phone numbers rule by rule, and measure the match rate after each rule.
#
# **AI-tutor.** An assistant may explain an encoding or a Unicode character; the rules and the table are yours.
#
# **Reference state.** `data/raw/text/customers_crm.csv` (UTF-8), `billing_legacy.csv` (Windows-1256),
# `billing_partner.csv` (UTF-8, decoded twice); `data/reference/billing_truth.csv` says which customer each account
# really is, for the check.
#
# **Tasks**
# - [ ] 1 · Read the legacy export in its code page (4')
# - [ ] 2 · Repair the partner file that was decoded twice (5')
# - [ ] 3 · A normalisation function, rule by rule (8')
# - [ ] 4 · Match rates before and after (8')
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
    while not Path("mirsal.py").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import re
import unicodedata
import pandas as pd
import mirsal as M

TEXT = M.RAW / "text"
crm = pd.read_csv(TEXT / "customers_crm.csv", dtype=str, encoding="utf-8")
truth = pd.read_csv(M.REF / "billing_truth.csv", dtype=str)
print(crm.head(3).to_string(index=False))

# %% [markdown]
# ## 1 · Read the legacy export in its code page (4')
#
# A file is bytes. UTF-8 is one way to turn bytes into text; Windows-1256 (Python's `cp1256`) is another, older one
# for Arabic. Read the legacy file as UTF-8 first and see what happens.

# %%
try:
    pd.read_csv(TEXT / "billing_legacy.csv", dtype=str, encoding="utf-8")
except UnicodeDecodeError as e:
    print("UTF-8 fails:", str(e)[:90])
print((TEXT / "billing_legacy.csv").read_bytes()[40:72])

# %% [markdown]
# ✏️ **Exercise** · Write `read_legacy()` with the right encoding.

# %%
def read_legacy() -> pd.DataFrame:
    # BEGIN SOLUTION
    return pd.read_csv(TEXT / "billing_legacy.csv", dtype=str, encoding="cp1256")
    # END SOLUTION


# %%
try:
    legacy = read_legacy()
except NotImplementedError:
    legacy = pd.read_csv(TEXT / "billing_legacy.csv", dtype=str, encoding="cp1256")
print(legacy.head(3).to_string(index=False))
M.check(legacy.customer_name.str.contains("[؀-ۿ]", regex=True).all(), f"{len(legacy):,} accounts, every name in Arabic letters")

# %% [markdown]
# ## 2 · Repair the partner file that was decoded twice (5')
#
# The partner file is valid UTF-8, but its names look like `ظپظ„ط§ظ†`. Someone read UTF-8 bytes as Windows-1256 and
# saved the result as UTF-8 again. Undo the wrong step: encode the text back to Windows-1256 bytes, then decode those
# bytes as UTF-8.
#
# ✏️ **Exercise** · Write `repair(s)`: the repaired text, or `s` unchanged when it does not round-trip.

# %%
partner = pd.read_csv(TEXT / "billing_partner.csv", dtype=str, encoding="utf-8")
print(partner.head(2).to_string(index=False))


def repair(s: str) -> str:
    # BEGIN SOLUTION
    try:
        return s.encode("cp1256").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s
    # END SOLUTION


# %%
try:
    fixed = partner.map(repair)
except NotImplementedError:
    def _r(s):
        try:
            return s.encode("cp1256").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return s
    fixed = partner.map(_r)
print(fixed.head(2).to_string(index=False))
M.check(not fixed.customer_name.str.contains("ط§|ظ„", regex=True).any(), f"{len(fixed)} partner names repaired")
billing = pd.concat([legacy, fixed], ignore_index=True)

# %% [markdown]
# ## 3 · A normalisation function, rule by rule (8')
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
# ## 4 · Match rates before and after (8')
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
# 1. A file fails to open as UTF-8. Is it broken?
#    <details><summary>Answer</summary>Not necessarily: it may be in another encoding. Windows-1256 and ISO-8859-6 are the
#    usual legacy ones for Arabic. Ask the producer, or test the candidates on a known name.</details>
# 2. Why not apply every normalisation rule to the stored names?
#    <details><summary>Answer</summary>The rules make a matching key; they also lose information (ة and ه are different
#    letters). Keep the original and store the key beside it.</details>
# 3. A rule raises the match rate. What else must you check?
#    <details><summary>Answer</summary>That the new matches are the right people: a rule that merges different customers
#    raises the rate and the error together.</details>
#
# **Carry forward.** `artifacts/D4_2/match_rates.csv`: the LO4 evidence, with the rules above.
