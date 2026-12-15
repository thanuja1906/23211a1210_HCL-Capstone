"""Create data/sample_students.csv (synthetic, anonymised)."""
import csv
import random

from models import SUBJECTS

random.seed(7)
first = ["Aarav", "Diya", "Kabir", "Meera", "Rohan", "Sana", "Vivaan", "Ishita", "Arjun", "Neha",
         "Karthik", "Priya", "Rahul", "Anaya", "Dev", "Tara", "Nikhil", "Sneha", "Aditya", "Pooja"]
last = ["Sharma", "Reddy", "Nair", "Iyer", "Khan", "Patel", "Das", "Rao", "Menon", "Gupta"]
depts = ["CSE", "ECE", "IT", "MECH", "CIVIL"]
rows, used = [], set()
for i in range(1, 41):
    while True:
        name = f"{random.choice(first)} {random.choice(last)}"
        if name not in used:
            used.add(name); break
    ability = random.gauss(68, 14)
    marks = [max(0, min(100, round(random.gauss(ability, 11)))) for _ in SUBJECTS]
    rows.append([f"R{i:03d}", name, random.choice(depts)] + marks)
with open("data/sample_students.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["roll_no", "name", "department"] + SUBJECTS); w.writerows(rows)
print(len(rows), "students written")
