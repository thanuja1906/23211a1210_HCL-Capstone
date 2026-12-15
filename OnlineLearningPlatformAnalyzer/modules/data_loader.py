
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

FILES = {
    "courses": "courses.csv",
    "student_info": "studentInfo.csv",
    "registration": "studentRegistration.csv",
    "assessments": "assessments.csv",
    "student_assessment": "studentAssessment.csv",
    "student_vle": "studentVle.csv",
    "vle": "vle.csv"
}


def inspect_dataset():
    for name, filename in FILES.items():
        path = DATA_DIR / filename

        if not path.exists():
            print(f"{filename} not found!")
            continue

        df = pd.read_csv(path, nrows=5)

        print("\n", "=" * 50)
        print("DATASET:", name)
        print("COLUMNS:", list(df.columns))
        print("SAMPLE RECORDS:")
        print(df.head(3))
