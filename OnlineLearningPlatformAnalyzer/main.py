import pandas as pd
from modules.data_loader import DATA_DIR
from modules.data_cleaner import (
    clean_student_info,
    clean_assessments,
    clean_student_vle
)
from modules.analytics import (
    get_overview,
    get_course_popularity,
    get_result_distribution,
    get_assessment_performance,
    get_daily_engagement,
    get_activity_types,
    get_at_risk_students
)
from modules.report_generator import export_csv


def main():
    print("Loading datasets...")

    courses = pd.read_csv(DATA_DIR / "courses.csv")
    students = pd.read_csv(DATA_DIR / "studentInfo.csv")
    registrations = pd.read_csv(DATA_DIR / "studentRegistration.csv")
    assessments = pd.read_csv(DATA_DIR / "assessments.csv")
    student_assessment = pd.read_csv(DATA_DIR / "studentAssessment.csv")
    vle = pd.read_csv(DATA_DIR / "studentVle.csv")
    vle_info = pd.read_csv(DATA_DIR / "vle.csv")

    print("Cleaning datasets...")

    students = clean_student_info(students)
    student_assessment = clean_assessments(student_assessment)
    vle = clean_student_vle(vle)

    print("\nGenerating analytics...")

    overview = get_overview(students, courses, registrations, vle)
    print("\nOVERVIEW")
    for key, value in overview.items():
        print(f"{key}: {value}")

    reports = {
        "course_popularity.csv": get_course_popularity(students),
        "result_distribution.csv": get_result_distribution(students),
        "assessment_performance.csv": get_assessment_performance(student_assessment),
        "daily_engagement.csv": get_daily_engagement(vle),
        "activity_types.csv": get_activity_types(vle, vle_info),
        "at_risk_students.csv": get_at_risk_students(
            students, registrations, vle
        )
    }

    for filename, df in reports.items():
        export_csv(df, filename)
        print(f"Generated: {filename}")

    print("\nAnalytics completed successfully!")


if __name__ == "__main__":
    main()
