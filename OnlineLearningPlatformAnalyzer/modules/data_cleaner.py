
import pandas as pd


def clean_student_info(df):
    df = df.copy()
    df.drop_duplicates(
        subset=["code_module", "code_presentation", "id_student"],
        inplace=True
    )
    df["final_result"] = df["final_result"].fillna("Unknown")
    df["gender"] = df["gender"].fillna("Unknown")
    return df


def clean_enrollments(df):
    df = df.copy()
    df.drop_duplicates(
        subset=["code_module", "code_presentation", "id_student"],
        inplace=True
    )
    return df


def clean_assessments(df):
    df = df.copy()
    df = df.drop_duplicates()
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df = df.dropna(subset=["score"])
    df = df[df["score"].between(0, 100)]
    return df


def clean_student_vle(df):
    df = df.copy()
    df = df.drop_duplicates()
    df["sum_click"] = pd.to_numeric(
        df["sum_click"], errors="coerce"
    )
    df = df.dropna(subset=["sum_click"])
    df = df[df["sum_click"] >= 0]
    return df
