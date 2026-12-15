"""Pandas analytics: totals, averages, grades, pass percentage, subject-wise performance."""
import pandas as pd

from models import GRADE_ORDER, PASS_MARK, SUBJECTS, grade_for


def with_results(df):
    """Add total, average, grade, result and failed_subjects columns."""
    out = df.copy()
    out[SUBJECTS] = out[SUBJECTS].astype(float)
    out["total"] = out[SUBJECTS].sum(axis=1).round(2)
    out["average"] = (out["total"] / len(SUBJECTS)).round(2)
    out["grade"] = [grade_for(a) for a in out["average"]]
    out["failed_subjects"] = [", ".join(s for s in SUBJECTS if row[s] < PASS_MARK) for _, row in out.iterrows()]
    out["result"] = ["Fail" if f else "Pass" for f in out["failed_subjects"]]
    return out


def summary(df):
    r = with_results(df)
    n = len(r)
    if n == 0:
        return {"students": 0, "passed": 0, "failed": 0, "pass_percentage": 0.0, "class_average": 0.0,
                "topper": None, "lowest": None}
    passed = int((r["result"] == "Pass").sum())
    top, low = r.loc[r["average"].idxmax()], r.loc[r["average"].idxmin()]
    return {"students": n, "passed": passed, "failed": n - passed,
            "pass_percentage": round(100 * passed / n, 2), "class_average": round(float(r["average"].mean()), 2),
            "topper": {"roll_no": top["roll_no"], "name": top["name"], "average": float(top["average"])},
            "lowest": {"roll_no": low["roll_no"], "name": low["name"], "average": float(low["average"])}}


def subject_stats(df):
    rows = []
    for s in SUBJECTS:
        col = pd.to_numeric(df[s], errors="coerce") if len(df) else pd.Series(dtype=float)
        rows.append({"subject": s,
                     "average": round(float(col.mean()), 2) if len(col) else 0.0,
                     "highest": float(col.max()) if len(col) else 0.0,
                     "lowest": float(col.min()) if len(col) else 0.0,
                     "pass_percentage": round(float((col >= PASS_MARK).mean() * 100), 2) if len(col) else 0.0})
    return pd.DataFrame(rows)


def grade_distribution(df):
    r = with_results(df)
    return r["grade"].value_counts().reindex(GRADE_ORDER, fill_value=0)


def department_report(df):
    r = with_results(df)
    if r.empty:
        return pd.DataFrame(columns=["department", "students", "average", "pass_percentage"])
    g = r.groupby("department")
    out = pd.DataFrame({"students": g.size(), "average": g["average"].mean().round(2),
                        "pass_percentage": g["result"].apply(lambda x: round(100 * (x == "Pass").mean(), 2))})
    return out.reset_index().sort_values("average", ascending=False)


def needs_support(df, average_threshold=50):
    """Students with a failed subject or an average below the threshold, with the reason."""
    r = with_results(df)
    mask = (r["result"] == "Fail") | (r["average"] < average_threshold)
    out = r[mask].copy()
    out["reason"] = [
        "; ".join(filter(None, [f"failed: {f}" if f else "", f"average below {average_threshold}" if a < average_threshold else ""]))
        for f, a in zip(out["failed_subjects"], out["average"])]
    return out.sort_values("average")
