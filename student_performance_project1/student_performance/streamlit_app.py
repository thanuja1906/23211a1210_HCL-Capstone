"""
Student Performance Analytics - Streamlit interface
Run:  streamlit run streamlit_app.py      (login: admin / admin123)
Uses the same modules and students.db as the menu application (main.py).
"""
import os
import tempfile

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from analytics import (department_report, needs_support, subject_stats, summary, with_results)
from auth import DEFAULT_PASSWORD, DEFAULT_USER, AuthStore
from charts import grade_distribution_chart, subject_average_chart
from csv_io import import_csv
from models import SUBJECTS, Student, ValidationError
from repository import DuplicateRollNumber, StudentNotFound, StudentRepository

DB = os.environ.get("SPA_DB", "students.db")
SAMPLE = "data/sample_students.csv"

st.set_page_config(page_title="Student Performance Analytics", page_icon="🎓", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 3.2rem; max-width: 1250px;}
.hero {background: linear-gradient(120deg,#1F3A5F 0%,#1A8F8F 100%); padding: 1.4rem 1.8rem;
       border-radius: 16px; color: white; margin-bottom: 1.2rem;}
.hero h1 {color: white; margin: 0; font-size: 1.9rem;}
.hero p {margin: .25rem 0 0; opacity: .88;}
div[data-testid="stMetric"] {background: white; border: 1px solid #E3E8EE; border-left: 5px solid #1A8F8F;
       padding: .8rem 1rem; border-radius: 12px; box-shadow: 0 1px 3px rgba(20,30,50,.06);}
div[data-testid="stMetricValue"] {color: #1F3A5F;}
.card {background: white; border: 1px solid #E3E8EE; border-radius: 14px; padding: 1rem 1.2rem;
       box-shadow: 0 1px 3px rgba(20,30,50,.06); margin-bottom: .6rem;}
.card h4 {margin: 0 0 .3rem; color: #1F3A5F;}
.badge {display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: .78rem; font-weight: 600;}
.b-green {background:#DDF3EC; color:#14705A;} .b-red {background:#FBE3E6; color:#A12B3C;}
.b-amber {background:#FCEFD6; color:#8A5A10;} .b-blue {background:#DFE9F7; color:#1F3A5F;}
section[data-testid="stSidebar"] {background: #FFFFFF; border-right: 1px solid #E3E8EE;}
</style>
""", unsafe_allow_html=True)


def hero(title, sub):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p></div>', unsafe_allow_html=True)


def show_fig(fig):
    st.pyplot(fig)
    plt.close(fig)


repo = StudentRepository(DB)

# ------------------------------------------------------------------ login gate
if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    hero("Student Performance Analytics", "Faculty login")
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        with st.form("login"):
            user = st.text_input("Username", key="login_user")
            pwd = st.text_input("Password", type="password", key="login_pwd")
            ok = st.form_submit_button("Sign in", type="primary", width="stretch")
        st.caption(f"First run: {DEFAULT_USER} / {DEFAULT_PASSWORD}")
        if ok:
            if AuthStore(DB).verify(user, pwd):
                st.session_state.user = user.strip().lower()
                st.rerun()
            else:
                st.error("Invalid username or password.")
    st.stop()

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown("### 🎓 Student Analytics")
    st.caption(f"Signed in as **{st.session_state.user}**")
    page = st.radio("Navigate", ["📊 Dashboard", "👥 Students", "✏️ Add / Update / Delete",
                                 "📁 Import & Export", "🆘 Needs Support"], label_visibility="collapsed")
    st.divider()
    if st.button("Sign out", width="stretch"):
        st.session_state.user = None
        st.rerun()
    st.caption(f"{repo.count()} students in database")


def load_sample():
    return import_csv(SAMPLE, repo)


# ================================================================== DASHBOARD
if page.endswith("Dashboard"):
    hero("Performance Dashboard", "Pass percentage, grades and subject-wise performance")
    df = repo.to_dataframe()
    if df.empty:
        st.info("No students yet. Add students, import a CSV, or load the sample data.")
        if st.button("Load sample data (40 students)", type="primary"):
            res = load_sample()
            st.success(f"{res.added} students loaded.")
            st.rerun()
        st.stop()
    s = summary(df)
    c = st.columns(5)
    c[0].metric("Students", s["students"])
    c[1].metric("Pass percentage", f"{s['pass_percentage']}%")
    c[2].metric("Class average", s["class_average"])
    c[3].metric("Failed students", s["failed"])
    c[4].metric("Topper average", s["topper"]["average"], s["topper"]["name"], delta_arrow="off", delta_color="off")
    st.write("")
    l, r = st.columns(2)
    with l:
        show_fig(grade_distribution_chart(df))
    with r:
        show_fig(subject_average_chart(df))
    st.subheader("Subject-wise performance")
    st.dataframe(subject_stats(df), hide_index=True, width="stretch", column_config={
        "subject": "Subject", "average": st.column_config.NumberColumn("Average", format="%.2f"),
        "highest": "Highest", "lowest": "Lowest",
        "pass_percentage": st.column_config.ProgressColumn("Pass %", format="%.1f%%", min_value=0, max_value=100)})
    st.subheader("Department-wise performance")
    st.dataframe(department_report(df), hide_index=True, width="stretch", column_config={
        "department": "Department", "students": "Students",
        "average": st.column_config.NumberColumn("Average", format="%.2f"),
        "pass_percentage": st.column_config.ProgressColumn("Pass %", format="%.1f%%", min_value=0, max_value=100)})

# ================================================================== STUDENTS
elif page.endswith("Students"):
    hero("Students", "Search, filter and open any student's result")
    df = with_results(repo.to_dataframe())
    if df.empty:
        st.info("No students yet.")
        st.stop()
    f = st.columns([3, 2, 2])
    q = f[0].text_input("Search by roll number, name or department", placeholder="e.g. R013, Kabir, ECE")
    depts = f[1].multiselect("Department", sorted(df["department"].unique()))
    res = f[2].selectbox("Result", ["All", "Pass", "Fail"])
    v = df
    if q.strip():
        t = q.strip().lower()
        v = v[v["roll_no"].str.lower().str.contains(t) | v["name"].str.lower().str.contains(t)
              | v["department"].str.lower().str.contains(t)]
    if depts:
        v = v[v["department"].isin(depts)]
    if res != "All":
        v = v[v["result"] == res]
    st.caption(f"{len(v)} of {len(df)} students")
    st.dataframe(v.drop(columns=["failed_subjects"]), hide_index=True, width="stretch", height=320, column_config={
        "roll_no": "Roll No", "name": "Name", "department": "Dept"})
    st.download_button("⬇ Download as CSV", v.to_csv(index=False), "students_report.csv", "text/csv")
    if len(v):
        st.subheader("Student result")
        pick = st.selectbox("Select a student", v["roll_no"].tolist(),
                            format_func=lambda x: f"{x} - {df.loc[df['roll_no'] == x, 'name'].iloc[0]}")
        stu = repo.get(pick)
        a, b = st.columns([1, 2])
        with a:
            kind = "b-green" if stu.result == "Pass" else "b-red"
            failed = ", ".join(stu.failed_subjects) if stu.failed_subjects else "none"
            st.markdown(f'<div class="card"><h4>{stu.name}</h4>{stu.roll_no} | {stu.department}<br>'
                        f'Total <b>{stu.total}</b> | Average <b>{stu.average}</b><br>Grade <b>{stu.grade}</b> '
                        f'<span class="badge {kind}">{stu.result}</span><br>Failed subjects: {failed}</div>',
                        unsafe_allow_html=True)
        with b:
            m = pd.DataFrame({"Subject": SUBJECTS, "Marks": [stu.marks[s] for s in SUBJECTS]})
            st.dataframe(m, hide_index=True, width="stretch", column_config={
                "Marks": st.column_config.ProgressColumn("Marks", format="%.1f", min_value=0, max_value=100)})

# ================================================================== ADD / UPDATE / DELETE
elif page.startswith("✏️"):
    hero("Manage Students", "Add, update or delete student records (all input is validated)")
    t_add, t_upd, t_del = st.tabs(["➕ Add", "✏️ Update", "🗑 Delete"])

    with t_add:
        with st.form("add_form", clear_on_submit=False):
            a1, a2, a3 = st.columns(3)
            roll = a1.text_input("Roll number", placeholder="e.g. R101")
            name = a2.text_input("Name")
            dept = a3.text_input("Department", placeholder="e.g. CSE")
            cols = st.columns(len(SUBJECTS))
            marks = {s: col.number_input(s, min_value=0.0, max_value=100.0, value=None, step=1.0, placeholder="0-100")
                     for s, col in zip(SUBJECTS, cols)}
            submitted = st.form_submit_button("Add student", type="primary")
        if submitted:
            try:
                stu = Student(roll, name, dept, marks)
                repo.add(stu)
                st.success(f"Added {stu.name} ({stu.roll_no}) - average {stu.average}, grade {stu.grade}, {stu.result}.")
            except (ValidationError, DuplicateRollNumber) as e:
                st.error(str(e))

    with t_upd:
        rolls = [s.roll_no for s in repo.all_students()]
        if not rolls:
            st.info("No students to update.")
        else:
            pick = st.selectbox("Student", rolls, key="upd_pick")
            cur = repo.get(pick)
            with st.form(f"upd_form_{pick}"):
                u1, u2 = st.columns(2)
                nname = u1.text_input("Name", value=cur.name)
                ndept = u2.text_input("Department", value=cur.department)
                ucols = st.columns(len(SUBJECTS))
                nmarks = {s: col.number_input(s, min_value=0.0, max_value=100.0, value=float(cur.marks[s]), step=1.0)
                          for s, col in zip(SUBJECTS, ucols)}
                go = st.form_submit_button("Save changes", type="primary")
            if go:
                try:
                    upd = repo.update(pick, nname, ndept, nmarks)
                    st.success(f"Updated {upd.roll_no}: average {upd.average}, grade {upd.grade}, {upd.result}.")
                except (ValidationError, StudentNotFound) as e:
                    st.error(str(e))

    with t_del:
        rolls = [s.roll_no for s in repo.all_students()]
        if not rolls:
            st.info("No students to delete.")
        else:
            dpick = st.selectbox("Student to delete", rolls, key="del_pick")
            sure = st.checkbox("I understand this cannot be undone")
            if st.button("Delete student", type="primary", disabled=not sure):
                try:
                    repo.delete(dpick)
                    st.success(f"Deleted {dpick}.")
                    st.rerun()
                except StudentNotFound as e:
                    st.error(str(e))

# ================================================================== IMPORT / EXPORT
elif page.startswith("📁"):
    hero("Import & Export", "Bring in student marks from CSV and download reports")
    left, right = st.columns(2)
    with left:
        st.subheader("Import CSV")
        st.caption("Columns: roll_no, name, department, " + ", ".join(SUBJECTS))
        up = st.file_uploader("Choose a CSV file", type="csv")
        if up is not None and st.button("Import file", type="primary"):
            with tempfile.NamedTemporaryFile("wb", suffix=".csv", delete=False) as tmp:
                tmp.write(up.getvalue())
            result = import_csv(tmp.name, repo)
            os.unlink(tmp.name)
            if result.added:
                st.success(f"{result.added} student(s) imported.")
            if result.duplicates:
                st.warning(f"{result.duplicates} duplicate roll number(s) skipped.")
            if result.errors:
                with st.expander(f"{len(result.errors)} problem(s) found", expanded=not result.added):
                    for e in result.errors:
                        st.write("• " + e)
        if st.button("Load sample data (40 students)"):
            r = load_sample()
            st.info(f"{r.added} imported, {r.duplicates} duplicates skipped.")
    with right:
        st.subheader("Export reports")
        df = repo.to_dataframe()
        if df.empty:
            st.info("Nothing to export yet.")
        else:
            st.download_button("⬇ All students with results", with_results(df).to_csv(index=False), "students_report.csv", "text/csv", width="stretch")
            st.download_button("⬇ Department-wise report", department_report(df).to_csv(index=False), "department_report.csv", "text/csv", width="stretch")
            st.download_button("⬇ Students needing support", needs_support(df).to_csv(index=False), "needs_support.csv", "text/csv", width="stretch")

# ================================================================== NEEDS SUPPORT
else:
    hero("Students Needing Academic Support", "Students with a failed subject or a low overall average")
    df = repo.to_dataframe()
    th = st.slider("Flag students with average below", 30, 80, 50)
    n = needs_support(df, th)
    c = st.columns(3)
    c[0].metric("Students flagged", len(n))
    c[1].metric("With a failed subject", int((n["result"] == "Fail").sum()) if len(n) else 0)
    c[2].metric("Share of batch", f"{100 * len(n) / len(df):.1f}%" if len(df) else "0%")
    if n.empty:
        st.success("No students need support at this threshold.")
    else:
        st.dataframe(n[["roll_no", "name", "department", "average", "grade", "reason"]], hide_index=True, width="stretch",
                     column_config={"roll_no": "Roll No", "name": "Name", "department": "Dept",
                                    "average": st.column_config.ProgressColumn("Average", format="%.1f", min_value=0, max_value=100),
                                    "reason": "Reason"})
        st.download_button("⬇ Download list", n.to_csv(index=False), "needs_support.csv", "text/csv")
