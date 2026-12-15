
import pandas as pd


def get_overview(students, courses, registrations, vle):
    return {
        "total_students": students["id_student"].nunique(),
        "total_courses": courses[
            ["code_module", "code_presentation"]
        ].drop_duplicates().shape[0],
        "total_enrollments": len(students),
        "total_clicks": int(vle["sum_click"].sum()),
        "completion_rate": round(
            students["final_result"].isin(
                ["Pass", "Distinction"]
            ).mean() * 100, 2
        )
    }


def get_course_popularity(students):
    return (
        students.groupby("code_module")["id_student"]
        .nunique()
        .reset_index(name="student_count")
        .sort_values("student_count", ascending=False)
    )


def get_result_distribution(students):
    return (
        students["final_result"]
        .value_counts()
        .reset_index()
        .rename(columns={
            "index": "result",
            "count": "student_count"
        })
    )


def get_assessment_performance(assessment):
    return assessment.groupby("id_assessment")["score"].mean().reset_index(
        name="average_score"
    )


def get_daily_engagement(vle):
    return (
        vle.groupby("date")["sum_click"]
        .sum()
        .reset_index()
        .sort_values("date")
    )


def get_activity_types(vle, vle_info):
    merged = vle.merge(
        vle_info[["id_site", "activity_type"]],
        on="id_site",
        how="left"
    )

    return (
        merged.groupby("activity_type")["sum_click"]
        .sum()
        .reset_index()
        .sort_values("sum_click", ascending=False)
    )


def get_at_risk_students(students, registration, vle):
    engagement = (
        vle.groupby("id_student")["sum_click"]
        .sum()
        .reset_index(name="total_clicks")
    )

    result = students.merge(
        engagement, on="id_student", how="left"
    )

    result["total_clicks"] = result["total_clicks"].fillna(0)

    result = result.merge(
        registration[
            ["id_student", "date_unregistration"]
        ].drop_duplicates("id_student"),
        on="id_student",
        how="left"
    )

    result["risk_reason"] = ""

    result.loc[
        result["total_clicks"] < 10,
        "risk_reason"
    ] += "Low engagement; "

    result.loc[
        result["final_result"].isin(["Fail", "Withdrawn"]),
        "risk_reason"
    ] += "Unsuccessful outcome; "

    return result[result["risk_reason"] != ""]
