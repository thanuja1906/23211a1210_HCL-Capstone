"""
Placement Analytics Dashboard (Streamlit)
Run:  streamlit run streamlit_app.py
Reads the reports produced by the PySpark pipeline (output/csv/*) and can re-run the pipeline.
"""
import glob, os, sqlite3, subprocess, sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title="Placement Analytics", page_icon="🎓", layout="wide")

NAVY, TEAL, AMBER, SLATE, RED = "#1F3A5F", "#1A8F8F", "#E8A33D", "#8A97A8", "#D1495B"
OUT = "output/csv"

st.markdown("""
<style>
.block-container {padding-top: 3.2rem; max-width: 1300px;}
.hero {background: linear-gradient(120deg,#1F3A5F 0%,#1A8F8F 100%); padding: 1.4rem 1.8rem;
       border-radius: 16px; color: white; margin-bottom: 1.2rem;}
.hero h1 {color: white; margin: 0; font-size: 1.9rem;}
.hero p {margin: .25rem 0 0; opacity: .88;}
div[data-testid="stMetric"] {background: white; border: 1px solid #E3E8EE; border-left: 5px solid #1A8F8F;
       padding: .8rem 1rem; border-radius: 12px; box-shadow: 0 1px 3px rgba(20,30,50,.06);}
div[data-testid="stMetricValue"] {color: #1F3A5F;}
.card {background: white; border: 1px solid #E3E8EE; border-radius: 14px; padding: 1rem 1.2rem;
       box-shadow: 0 1px 3px rgba(20,30,50,.06); margin-bottom: .6rem;}
.card h4 {margin: 0 0 .2rem; color: #1F3A5F;}
.badge {display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: .78rem; font-weight: 600;}
.b-green {background:#DDF3EC; color:#14705A;} .b-red {background:#FBE3E6; color:#A12B3C;}
.b-amber {background:#FCEFD6; color:#8A5A10;} .b-blue {background:#DFE9F7; color:#1F3A5F;}
section[data-testid="stSidebar"] {background: #FFFFFF; border-right: 1px solid #E3E8EE;}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ data helpers
def _path(name):
    f = glob.glob(f"{OUT}/{name}/part-*.csv")
    return f[0] if f else None


@st.cache_data(show_spinner=False)
def _read(path, mtime):
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def load(name):
    p = _path(name)
    return _read(p, os.path.getmtime(p)) if p else None


def run_pipeline():
    if not os.path.isdir("data"):
        subprocess.run([sys.executable, "generate_data.py"], check=False)
    with open("run_log.txt", "w") as log:
        rc = subprocess.call([sys.executable, "placement_pipeline.py"], stdout=log, stderr=subprocess.STDOUT)
    st.cache_data.clear()
    return rc == 0


def style(fig, h=360):
    fig.update_layout(template="plotly_white", height=h, margin=dict(l=10, r=10, t=50, b=10),
                      font=dict(family="sans-serif", size=13), title_font=dict(size=16, color=NAVY),
                      legend=dict(orientation="h", y=-0.2), paper_bgcolor="white", plot_bgcolor="white")
    return fig


def card(title, body, badge=None, kind="b-blue"):
    b = f'<span class="badge {kind}">{badge}</span>' if badge else ""
    st.markdown(f'<div class="card"><h4>{title} {b}</h4><div>{body}</div></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown("### 🎓 Placement Analytics")
    st.caption("PySpark pipeline + Streamlit dashboard")
    page = st.radio("Navigate", ["📊 Dashboard", "🏫 Departments", "🏢 Companies", "🔎 Student Explorer",
                                 "🧹 Data Quality", "🧮 SQL Console"], label_visibility="collapsed")
    st.divider()
    if st.button("🔄 Re-run Spark pipeline", width="stretch"):
        with st.spinner("Running PySpark pipeline (about a minute)..."):
            ok = run_pipeline()
        if ok:
            st.success("Reports refreshed.")
            st.rerun()
        else:
            st.error("Pipeline failed - see run_log.txt")
    p = _path("overall_summary")
    if p:
        st.caption("Reports generated: " + pd.Timestamp(os.path.getmtime(p), unit="s").strftime("%d %b %Y, %H:%M"))
    st.caption("All data is anonymized and synthetic.")

# ------------------------------------------------------------------ first-run screen
if load("overall_summary") is None:
    st.markdown('<div class="hero"><h1>Placement Analytics</h1><p>No reports found yet.</p></div>', unsafe_allow_html=True)
    st.info("Run the PySpark pipeline once to generate the reports.")
    if st.button("▶ Run pipeline now", type="primary"):
        with st.spinner("Running PySpark pipeline (about a minute)..."):
            ok = run_pipeline()
        if ok:
            st.rerun()
        else:
            st.error("Pipeline failed - see run_log.txt")
    st.stop()

overall = load("overall_summary").iloc[0]
dept = load("department_summary")
comp = load("company_summary")
trend = load("monthly_trend")
apps = load("applications_enriched")
prof = load("student_profile")
dq = load("data_quality_report")
notapp = load("students_not_applied")
quar = load("quarantined_applications")
topstu = load("top_students_by_dept")


def hero(title, sub):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p></div>', unsafe_allow_html=True)


# ================================================================== DASHBOARD
if page.endswith("Dashboard"):
    hero("Placement Overview", "Department-wise, company-wise and overall placement progress for the 2026 batch")
    c = st.columns(5)
    c[0].metric("Total students", int(overall.total_students))
    c[1].metric("Eligible", int(overall.eligible_students), f"{overall.eligible_students / overall.total_students:.0%} of batch", delta_color="off", delta_arrow="off")
    c[2].metric("Applied", int(overall.students_applied), f"{int(overall.total_applications)} applications", delta_color="off", delta_arrow="off")
    c[3].metric("Placed", int(overall.students_placed))
    c[4].metric("Placement rate", f"{overall.placement_pct_of_all:.1f}%", f"{overall.placement_pct_of_eligible:.1f}% of eligible", delta_color="off", delta_arrow="off")
    st.write("")

    l, r = st.columns(2)
    d = dept[dept.department != "UNKNOWN"].sort_values("placement_rate_pct", ascending=False)
    fig = px.bar(d, x="department", y="placement_rate_pct", text="placement_rate_pct", title="Placement rate by department (%)",
                 color="placement_rate_pct", color_continuous_scale=[[0, "#B8DADA"], [1, TEAL]])
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(coloraxis_showscale=False, xaxis_title=None, yaxis_title=None)
    l.plotly_chart(style(fig), width="stretch")

    stat = apps.status.value_counts()
    progressed = int(stat.get("Shortlisted", 0) + stat.get("Selected", 0))
    fun = go.Figure(go.Funnel(y=["Applications", "Shortlisted or selected", "Selected"],
                              x=[len(apps), progressed, int(stat.get("Selected", 0))],
                              textinfo="value+percent initial", marker=dict(color=[NAVY, TEAL, AMBER])))
    fun.update_layout(title="Recruitment funnel")
    r.plotly_chart(style(fun), width="stretch")

    l, r = st.columns(2)
    cs = comp.sort_values("selected")
    fig = px.bar(cs, x="selected", y="company_name", orientation="h", text="selected", title="Students selected per company")
    fig.update_traces(marker_color=NAVY, textposition="outside")
    fig.update_layout(xaxis_title=None, yaxis_title=None)
    l.plotly_chart(style(fig), width="stretch")

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=trend.month, y=trend.applications, name="Applications", marker_color="#B8DADA")
    fig.add_scatter(x=trend.month, y=trend.cumulative_selected, name="Cumulative offers", mode="lines+markers",
                    line=dict(color=AMBER, width=3), secondary_y=True)
    fig.update_yaxes(rangemode="tozero", tickformat="d", secondary_y=False)
    fig.update_yaxes(rangemode="tozero", tickformat="d", secondary_y=True, showgrid=False)
    fig.update_layout(title="Monthly applications and cumulative offers")
    r.plotly_chart(style(fig), width="stretch")

    best_d = d.iloc[0]; best_c = comp.sort_values(["selected", "selection_rate_pct"], ascending=False).iloc[0]
    low_c = comp.sort_values("selected").iloc[0]
    st.subheader("Key insights")
    i = st.columns(3)
    with i[0]: card("Strongest department", f"<b>{best_d.department}</b> leads with a {best_d.placement_rate_pct:.1f}% placement rate ({int(best_d.placed)} of {int(best_d.total_students)}).", "Department", "b-green")
    with i[1]: card("Most selective hiring", f"<b>{best_c.company_name}</b> made the most offers ({int(best_c.selected)}), a {best_c.selection_rate_pct:.1f}% selection rate.", "Company", "b-blue")
    with i[2]: card("Untapped pool", f"<b>{len(notapp)}</b> students never applied; <b>{int(notapp.eligible.sum())}</b> of them are eligible.", "Action", "b-amber")

# ================================================================== DEPARTMENTS
elif page.endswith("Departments"):
    hero("Department Analysis", "Eligibility, placement and assessment performance by department")
    d = dept.copy()
    d["not_eligible"] = d.total_students - d.eligible
    fig = go.Figure()
    fig.add_bar(x=d.department, y=d.total_students, name="Total students", marker_color="#C9D3DE")
    fig.add_bar(x=d.department, y=d.eligible, name="Eligible", marker_color=TEAL)
    fig.add_bar(x=d.department, y=d.placed, name="Placed", marker_color=AMBER)
    fig.update_layout(barmode="group", title="Students, eligible and placed by department")
    st.plotly_chart(style(fig, 380), width="stretch")

    st.dataframe(d.drop(columns="not_eligible"), hide_index=True, width="stretch", column_config={
        "department": "Department", "total_students": "Students", "eligible": "Eligible", "placed": "Placed",
        "avg_cgpa": st.column_config.NumberColumn("Avg CGPA", format="%.2f"),
        "avg_assessment": st.column_config.NumberColumn("Avg assessment", format="%.1f"),
        "placement_rate_pct": st.column_config.ProgressColumn("Placement rate", format="%.1f%%", min_value=0, max_value=100)})

    st.subheader("Top students by assessment score")
    sel = st.selectbox("Department", sorted(topstu.department.unique()))
    t = topstu[topstu.department == sel].sort_values("rank_in_dept")
    cols = st.columns(max(len(t), 1))
    for col, (_, row) in zip(cols, t.iterrows()):
        with col:
            card(f"#{int(row.rank_in_dept)} {row['name']}", f"ID {row.student_id}<br>CGPA <b>{row.cgpa}</b> | Score <b>{row.avg_score}</b>",
                 "Top 3", "b-green")

# ================================================================== COMPANIES
elif page.endswith("Companies"):
    hero("Company Analysis", "Applications, shortlists and selections for every recruiter")
    n = st.slider("Show top N companies", 1, len(comp), 3)
    top = comp.sort_values(["selected", "selection_rate_pct", "package_lpa"], ascending=False).head(n)
    cols = st.columns(min(n, 4))
    for k, (_, row) in enumerate(top.iterrows()):
        with cols[k % len(cols)]:
            card(f"#{k + 1} {row.company_name}", f"{row.job_role} | {row.package_lpa} LPA<br>"
                 f"<b>{int(row.selected)}</b> selected of {int(row.applications)} ({row.selection_rate_pct:.1f}%)", "Top", "b-green")
    l, r = st.columns(2)
    fig = go.Figure()
    for lab, colr in [("applications", "#C9D3DE"), ("shortlisted", TEAL), ("selected", AMBER)]:
        fig.add_bar(x=comp.company_name, y=comp[lab], name=lab.title(), marker_color=colr)
    fig.update_layout(barmode="group", title="Applications, shortlisted and selected")
    l.plotly_chart(style(fig, 380), width="stretch")
    fig = px.scatter(comp, x="package_lpa", y="selection_rate_pct", size="applications", text="company_name",
                     title="Package vs selection rate (bubble = applications)", color_discrete_sequence=[NAVY])
    fig.update_traces(textposition="top center")
    fig.update_layout(xaxis_title="Package (LPA)", yaxis_title="Selection rate (%)")
    r.plotly_chart(style(fig, 380), width="stretch")
    st.dataframe(comp, hide_index=True, width="stretch", column_config={
        "selection_rate_pct": st.column_config.ProgressColumn("Selection rate", format="%.1f%%", min_value=0, max_value=100),
        "selection_rank": "Rank", "applied_below_criteria": "Below criteria"})

# ================================================================== STUDENT EXPLORER
elif page.endswith("Student Explorer"):
    hero("Student Explorer", "Filter the batch and open any student's profile and applications")
    placed_ids = set(apps.loc[apps.status == "Selected", "student_id"])
    n_apps = apps.groupby("student_id").size()
    s = prof.copy()
    s["applications"] = s.student_id.map(n_apps).fillna(0).astype(int)
    s["placed"] = s.student_id.isin(placed_ids)
    f = st.columns([2, 2, 2, 3])
    depts = f[0].multiselect("Department", sorted(s.department.unique()))
    elig = f[1].selectbox("Eligibility", ["All", "Eligible only", "Not eligible"])
    status = f[2].selectbox("Placement", ["All", "Placed", "Not placed", "Never applied"])
    q = f[3].text_input("Search by ID or name", placeholder="e.g. S0023 or Student_0045")
    lo, hi = float(s.cgpa.min(skipna=True)), float(s.cgpa.max(skipna=True))
    cg = st.slider("CGPA range", round(lo, 1), round(hi + 0.05, 1), (round(lo, 1), round(hi + 0.05, 1)), 0.1)
    full = (cg[0] <= round(lo, 1) and cg[1] >= round(hi + 0.05, 1))
    v = s if full else s[(s.cgpa >= cg[0]) & (s.cgpa <= cg[1])]   # untouched slider keeps students with missing CGPA
    if depts: v = v[v.department.isin(depts)]
    if elig == "Eligible only": v = v[v.eligible]
    if elig == "Not eligible": v = v[~v.eligible]
    if status == "Placed": v = v[v.placed]
    if status == "Not placed": v = v[~v.placed]
    if status == "Never applied": v = v[v.applications == 0]
    if q: v = v[v.student_id.str.contains(q, case=False) | v["name"].str.contains(q, case=False)]
    st.caption(f"{len(v)} students match")
    st.dataframe(v, hide_index=True, width="stretch", height=300)
    st.download_button("⬇ Download filtered list (CSV)", v.to_csv(index=False), "students_filtered.csv", "text/csv")

    if len(v):
        st.subheader("Student profile")
        pick = st.selectbox("Select a student", v.student_id.tolist(),
                            format_func=lambda x: f"{x} - {s.loc[s.student_id == x, 'name'].iloc[0]}")
        row = s[s.student_id == pick].iloc[0]
        a, b = st.columns([1, 2])
        with a:
            tags = ('<span class="badge b-green">Eligible</span> ' if row.eligible else '<span class="badge b-red">Not eligible</span> ')
            tags += '<span class="badge b-amber">Placed</span>' if row.placed else '<span class="badge b-blue">Not placed</span>'
            avg = "n/a" if pd.isna(row.avg_score) else f"{row.avg_score:.1f}"
            card(row["name"], f"{row.student_id} | {row.department}<br>CGPA <b>{row.cgpa}</b> | Backlogs <b>{int(row.backlogs)}</b><br>"
                 f"Assessment avg <b>{avg}</b><br>{tags}")
        with b:
            sa = apps[apps.student_id == pick][["company_name", "job_role", "package_lpa", "status", "application_date", "meets_company_criteria"]]
            if len(sa):
                st.dataframe(sa, hide_index=True, width="stretch")
            else:
                st.info("No valid applications for this student.")

# ================================================================== DATA QUALITY
elif page.endswith("Data Quality"):
    hero("Data Quality", "What the cleaning stage found and how each issue was handled")
    c = st.columns(3)
    c[0].metric("Issues logged", len(dq))
    c[1].metric("Rows affected", int(dq.rows_affected.sum()))
    c[2].metric("Quarantined applications", len(quar))
    fig = px.bar(dq.sort_values("rows_affected"), x="rows_affected", y="issue", color="dataset", orientation="h",
                 title="Rows affected per issue", color_discrete_sequence=[NAVY, TEAL, AMBER])
    fig.update_layout(yaxis_title=None, xaxis_title=None)
    st.plotly_chart(style(fig, 380), width="stretch")
    t1, t2, t3 = st.tabs(["Data-quality log", "Quarantined applications", "Students who never applied"])
    t1.dataframe(dq, hide_index=True, width="stretch")
    t2.dataframe(quar, hide_index=True, width="stretch")
    t2.caption("Rejected because the company or student ID does not exist in the master data.")
    t3.dataframe(notapp, hide_index=True, width="stretch")
    t3.download_button("⬇ Download (CSV)", notapp.to_csv(index=False), "students_not_applied.csv", "text/csv")

# ================================================================== SQL CONSOLE
else:
    hero("SQL Console", "Query the reports with SQL (read-only). Tables: students, applications, companies, departments")
    samples = {
        "Placement by department": "SELECT department, COUNT(*) AS students, SUM(placed) AS placed\nFROM (SELECT s.department, s.student_id,\n      MAX(CASE WHEN a.status='Selected' THEN 1 ELSE 0 END) AS placed\n      FROM students s LEFT JOIN applications a ON s.student_id = a.student_id\n      GROUP BY s.department, s.student_id)\nGROUP BY department ORDER BY placed DESC",
        "Highest packages offered": "SELECT student_id, company_name, package_lpa, status FROM applications\nWHERE status = 'Selected' ORDER BY package_lpa DESC LIMIT 10",
        "Top 5 by assessment score": "SELECT student_id, name, department, cgpa, avg_score FROM students\nWHERE avg_score IS NOT NULL ORDER BY avg_score DESC LIMIT 5",
        "Selected below company criteria": "SELECT student_id, company_name, cgpa, backlogs FROM applications\nWHERE status = 'Selected' AND meets_company_criteria = 0",
    }
    choice = st.selectbox("Sample queries", list(samples))
    query = st.text_area("Query", samples[choice], height=150, key=f"q_{choice}")
    if st.button("▶ Run query", type="primary"):
        if not query.strip().lower().startswith("select"):
            st.error("Only SELECT queries are allowed.")
        else:
            con = sqlite3.connect(":memory:")
            prof.to_sql("students", con, index=False)
            apps.assign(meets_company_criteria=apps.meets_company_criteria.astype(int)).to_sql("applications", con, index=False)
            comp.to_sql("companies", con, index=False)
            dept.to_sql("departments", con, index=False)
            try:
                res = pd.read_sql_query(query.rstrip().rstrip(";"), con)
                st.success(f"{len(res)} rows")
                st.dataframe(res, hide_index=True, width="stretch")
                st.download_button("⬇ Download result (CSV)", res.to_csv(index=False), "query_result.csv", "text/csv")
            except Exception as e:
                st.error(f"Query error: {e}")
            finally:
                con.close()
