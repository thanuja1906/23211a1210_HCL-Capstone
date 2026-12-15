"""Generate ANONYMIZED sample datasets for the placement analytics project.
Deliberately injects data-quality problems so the cleaning logic can be tested."""
import csv, random
from datetime import date, timedelta

random.seed(42)
OUT = "data"

# ---------- students ----------
dept_variants = {
    "CSE": ["CSE", "cse", "Computer Science", "CSE "],
    "ECE": ["ECE", "ece", "Electronics", "ECE "],
    "IT": ["IT", "it", "Information Technology"],
    "MECH": ["MECH", "Mechanical", "mech"],
    "CIVIL": ["CIVIL", "Civil", "civil "],
}
students = []
for i in range(1, 201):
    d = random.choice(list(dept_variants))
    cgpa = round(random.uniform(5.0, 9.8), 2)
    backlogs = random.choices([0, 1, 2, 3], weights=[70, 15, 10, 5])[0]
    students.append([f"S{i:04d}", f"Student_{i:04d}", random.choice(dept_variants[d]), cgpa, 2026, backlogs])
# inject issues
students.append(list(students[5]))                         # exact duplicate
dup = list(students[17]); dup[3] = 7.1; students.append(dup)   # duplicate ID, different cgpa
students[30][3] = ""                                        # missing cgpa
students[44][2] = ""                                        # missing department
students.append(["", "Student_NOID", "CSE", 8.0, 2026, 0])  # missing student_id

# ---------- assessments ----------
assess = []
for s in students[:200]:
    if random.random() < 0.93:   # ~7% never took the assessment
        row = [s[0]] + [random.randint(35, 100) for _ in range(3)]
        assess.append(row)
assess[10][2] = ""      # missing coding score
assess[22][1] = ""      # missing aptitude score
assess.append(list(assess[3]))   # duplicate assessment row

# ---------- companies ----------
companies = [
    ["C01", "Orion Systems",   "Software Engineer",  6.0, 7.0, 0],
    ["C02", "BlueWave Tech",   "Data Analyst",       5.5, 7.5, 1],
    ["C03", "Nimbus Cloud",    "Cloud Engineer",     8.0, 7.0, 0],
    ["C04", "Helix Electronics","Embedded Engineer", 5.0, 6.5, 1],
    ["C05", "Granite Infra",   "Site Engineer",      4.2, 6.0, 2],
    ["C06", "Pulse Analytics", "Big Data Engineer",  9.0, 7.5, 0],
    ["C07", "Vertex Motors",   "Design Engineer",    4.8, 6.5, 1],
]

# ---------- applications ----------
statuses = ["Applied", "Shortlisted", "Selected", "Rejected"]
base = date(2026, 8, 1)
apps, n = [], 1
valid_ids = [s[0] for s in students[:200]]
for sid in random.sample(valid_ids, 150):          # 50 students never apply
    for cid in random.sample([c[0] for c in companies], random.randint(1, 3)):
        st = random.choices(statuses, weights=[25, 25, 15, 35])[0]
        apps.append([f"A{n:05d}", sid, cid, st, (base + timedelta(days=random.randint(0, 120))).isoformat()])
        n += 1
apps.append(list(apps[4]))                                          # exact duplicate
d2 = list(apps[9]); d2[0] = f"A{n:05d}"; n += 1; apps.append(d2)    # same student+company, new app id
apps.append([f"A{n:05d}", valid_ids[3], "C99", "Applied", "2026-09-01"]); n += 1   # unknown company
apps.append([f"A{n:05d}", "S9999", "C01", "Selected", "2026-09-02"]); n += 1       # unknown student

def write(name, header, rows):
    with open(f"{OUT}/{name}", "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

write("students.csv", ["student_id","name","department","cgpa","graduation_year","backlogs"], students)
write("assessments.csv", ["student_id","aptitude_score","coding_score","communication_score"], assess)
write("companies.csv", ["company_id","company_name","job_role","package_lpa","min_cgpa","max_backlogs"], companies)
write("applications.csv", ["application_id","student_id","company_id","status","application_date"], apps)
print(f"students={len(students)} assessments={len(assess)} companies={len(companies)} applications={len(apps)}")
