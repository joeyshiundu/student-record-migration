"""Create messy MOCK student records for the migration project."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)  # same data on every run
Path("data/raw").mkdir(parents=True, exist_ok=True)

FIRST = ["Amina", "Brian", "Cynthia", "David", "Esther", "Felix", "Grace", "Hassan"]
LAST = ["Otieno", "Wanjiku", "Mutua", "Chebet", "Abdi", "Njoroge", "Achieng", "Kiprop"]
COURSES = {"MCS": "Mathematics and Computer Science", "IT": "Information Technology",
           "STA": "Statistics"}

rows = []
for n in range(1, 201):
    dob = date(2000, 1, 1) + timedelta(days=random.randrange(2000))
    phone = f"7{random.randrange(10**8):08d}"  # made-up numbers
    rows.append({
        "student_id": f"S{n:04d}",
        "full_name": f"{random.choice(FIRST)} {random.choice(LAST)}",
        "date_of_birth": dob.strftime(random.choice(["%Y-%m-%d", "%d/%m/%Y", "%d %b %Y"])),
        "phone": random.choice(["0", "+254", "254 "]) + phone,
        "course_code": random.choice(list(COURSES)),
    })

# Deliberate errors
for row in random.sample(rows, 10):
    row["phone"] = ""
for row in random.sample(rows, 8):
    row["full_name"] = "  " + row["full_name"].upper() + " "
for row in random.sample(rows, 5):
    row["date_of_birth"] = "31/02/2002"  # impossible date
for row in random.sample(rows, 4):
    row["course_code"] = "XXX"  # unknown course
rows += [dict(row) for row in random.sample(rows, 12)]  # duplicates
random.shuffle(rows)

def save(name, data):
    with open(f"data/raw/{name}", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"{name}: {len(data)} rows")

save("students.csv", rows)
save("courses.csv", [{"course_code": k, "course_name": v} for k, v in COURSES.items()])
