"""Clean both sources, separate bad rows and check every row is accounted for."""
from pathlib import Path
import pandas as pd

raw = Path("data/raw")
files = ["students.csv", "forms.csv"]
df = pd.concat(
    [pd.read_csv(raw / f, dtype=str).assign(source=f) for f in files],
    ignore_index=True,
)
courses = pd.read_csv(raw / "courses.csv", dtype=str)
total = len(df)

# Remove exact duplicates
df = df[~df.duplicated()].copy()
duplicates = total - len(df)

# Tidy names
df["full_name"] = df["full_name"].str.strip().str.title()

# Parse each known date format explicitly, so day and month are never guessed
dates = pd.Series(pd.NaT, index=df.index)
for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d %b %Y"]:
    dates = dates.fillna(pd.to_datetime(df["date_of_birth"], format=fmt, errors="coerce"))

# Phones become +254XXXXXXXXX. A missing phone is allowed and stays blank.
digits = df["phone"].fillna("").str.replace(r"\D", "", regex=True)
df["phone"] = ("+254" + digits.str[-9:]).where(digits.str.len() >= 9, "")

# Reject rows that cannot be trusted, and say why
bad_date = dates.isna()
bad_course = ~df["course_code"].isin(courses["course_code"])
reason = bad_date.map({True: "invalid date; ", False: ""}) + \
         bad_course.map({True: "unknown course; ", False: ""})
rejected = df[reason != ""].assign(reason=reason.str.rstrip("; "))

clean = df[reason == ""].copy()
clean["date_of_birth"] = dates[reason == ""].dt.strftime("%Y-%m-%d")

Path("data/processed").mkdir(parents=True, exist_ok=True)
clean.to_csv("data/processed/students_clean.csv", index=False)
rejected.to_csv("data/processed/students_rejected.csv", index=False)

# Reconciliation
assert total == len(clean) + len(rejected) + duplicates, "Rows are unaccounted for"
assert clean["student_id"].is_unique, "Repeated student ID"
report = (f"source rows: {total}\nclean: {len(clean)}\n"
          f"rejected: {len(rejected)}\nduplicates removed: {duplicates}")
print(report)
Path("reports").mkdir(exist_ok=True)
Path("reports/reconciliation.txt").write_text(report + "\n", encoding="utf-8")