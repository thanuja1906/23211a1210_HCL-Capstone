
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# =========================================================
# PAGE CONFIG
# =========================================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "raw"
OUTPUT = ROOT / "outputs"

st.set_page_config(
    page_title="EduPulse | Learning Intelligence",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM DESIGN
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f4f7fc;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101d35,#172d50);
}

[data-testid="stSidebar"] * {
    color: #eef4ff !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 8px 10px;
    border-radius: 8px;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

.hero {
    background: linear-gradient(110deg,#13294b,#2457a6);
    border-radius: 18px;
    padding: 27px 30px;
    color: white;
    margin-bottom: 24px;
}

.hero h1 {
    font-size: 29px;
    font-weight: 800;
    margin: 0;
    color: white;
}

.hero p {
    color: #dbe8ff;
    margin: 8px 0 0 0;
    font-size: 14px;
}

.kpi {
    background: white;
    border: 1px solid #e6ebf3;
    border-radius: 15px;
    padding: 19px 20px;
    min-height: 122px;
    box-shadow: 0 4px 15px rgba(26,48,85,.045);
}

.kpi-label {
    color: #718096;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: .5px;
}

.kpi-value {
    color: #172b4d;
    font-size: 27px;
    font-weight: 800;
    margin-top: 10px;
}

.kpi-note {
    color: #8492a6;
    font-size: 11px;
    margin-top: 5px;
}

.section-head {
    font-size: 19px;
    font-weight: 750;
    color: #1c3152;
    margin-top: 20px;
    margin-bottom: 12px;
}

.info-card {
    background: white;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #e6ebf3;
}

div[data-testid="stPlotlyChart"] {
    background: white;
    border-radius: 13px;
    padding: 7px;
    border: 1px solid #e8edf5;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #e6ebf3;
    border-radius: 12px;
}

.stButton button, .stDownloadButton button {
    border-radius: 9px;
    font-weight: 600;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# DATA LOADING
# =========================================================

@st.cache_data(show_spinner="Loading learning analytics...")
def load_data():

    students = pd.read_csv(DATA / "studentInfo.csv")
    courses = pd.read_csv(DATA / "courses.csv")
    assessments = pd.read_csv(DATA / "assessments.csv")
    student_assessment = pd.read_csv(DATA / "studentAssessment.csv")

    daily_path = OUTPUT / "daily_engagement.csv"
    activity_path = OUTPUT / "activity_types.csv"
    risk_path = OUTPUT / "at_risk_students.csv"

    daily = pd.read_csv(daily_path) if daily_path.exists() else pd.DataFrame()
    activity = pd.read_csv(activity_path) if activity_path.exists() else pd.DataFrame()
    risk = pd.read_csv(risk_path) if risk_path.exists() else pd.DataFrame()

    return students, courses, assessments, student_assessment, daily, activity, risk


try:
    students, courses, assessments, student_assessment, daily, activity, risk = load_data()
except Exception as e:
    st.error(f"Could not load the project datasets: {e}")
    st.stop()

# =========================================================
# DATA PREPARATION
# =========================================================

students = students.drop_duplicates(
    subset=["code_module", "code_presentation", "id_student"]
)

students["final_result"] = students["final_result"].fillna("Unknown")

student_assessment = student_assessment.copy()
student_assessment["score"] = pd.to_numeric(
    student_assessment["score"], errors="coerce"
)
student_assessment = student_assessment[
    student_assessment["score"].between(0, 100)
]

assessment_data = student_assessment.merge(
    assessments,
    on="id_assessment",
    how="left"
)

# =========================================================
# FORMATTING HELPERS
# =========================================================

def kpi(label, value, note=""):
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def heading(title, subtitle=None):
    st.markdown(f'<div class="section-head">{title}</div>',
                unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)


def plot(fig, height=350):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=20, r=20, t=55, b=25),
        font=dict(family="Inter", color="#344563"),
        paper_bgcolor="white",
        plot_bgcolor="white",
        legend_title_text=""
    )
    st.plotly_chart(fig, use_container_width=True)


def hero(title, subtitle):
    st.markdown(f"""
    <div class="hero">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def format_number(value):
    return f"{int(value):,}"


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.markdown("# 📘 EduPulse")
st.sidebar.caption("LEARNING INTELLIGENCE PLATFORM")
st.sidebar.divider()

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Dashboard",
        "Course Insights",
        "Student Performance",
        "Engagement Analytics",
        "At-Risk Monitoring",
        "Data Explorer"
    ]
)

st.sidebar.divider()
st.sidebar.markdown("### Dataset")
st.sidebar.caption("Open University Learning Analytics Dataset")
st.sidebar.caption(f"{students['id_student'].nunique():,} unique students")
st.sidebar.caption(f"{len(students):,} course enrollments")

st.sidebar.divider()
st.sidebar.caption("EduPulse | Academic Analytics Project")

# =========================================================
# GLOBAL FILTERS
# =========================================================

st.sidebar.markdown("### ANALYTICS FILTERS")

course_options = ["All Courses"] + sorted(
    students["code_module"].dropna().unique().tolist()
)

selected_course = st.sidebar.selectbox(
    "Course",
    course_options
)

if selected_course == "All Courses":
    course_filtered = students.copy()
    assessment_filtered = assessment_data.copy()
else:
    course_filtered = students[
        students["code_module"] == selected_course
    ].copy()

    assessment_filtered = assessment_data[
        assessment_data["id_assessment"].isin(
            assessments.loc[
                assessments["code_module"] == selected_course,
                "id_assessment"
            ]
        )
    ].copy()

presentation_options = ["All Presentations"] + sorted(
    course_filtered["code_presentation"].dropna().unique().tolist()
)

selected_presentation = st.sidebar.selectbox(
    "Course Presentation",
    presentation_options
)

if selected_presentation != "All Presentations":
    course_filtered = course_filtered[
        course_filtered["code_presentation"] == selected_presentation
    ]

    if selected_course != "All Courses":
        assessment_filtered = assessment_filtered.merge(
            assessments[["id_assessment", "code_presentation"]].drop_duplicates(),
            on="id_assessment",
            how="left"
        )
        assessment_filtered = assessment_filtered[
            assessment_filtered["code_presentation"] == selected_presentation
        ]

# =========================================================
# CALCULATED METRICS
# =========================================================

total_students = course_filtered["id_student"].nunique()
enrollments = len(course_filtered)

success_count = course_filtered["final_result"].isin(
    ["Pass", "Distinction"]
).sum()

success_rate = (
    success_count / enrollments * 100 if enrollments else 0
)

withdrawn = (
    course_filtered["final_result"] == "Withdrawn"
).sum()

withdrawal_rate = (
    withdrawn / enrollments * 100 if enrollments else 0
)

avg_score = (
    assessment_filtered["score"].mean()
    if not assessment_filtered.empty else 0
)

# =========================================================
# DASHBOARD
# =========================================================

if page == "Dashboard":

    hero(
        "Learning Analytics Dashboard",
        "A unified view of student outcomes, course performance and digital engagement."
    )

    st.caption(
        f"Current view: {selected_course} | {selected_presentation}"
    )

    a, b, c, d = st.columns(4)

    with a:
        kpi("UNIQUE STUDENTS", format_number(total_students),
            "Students in selected view")

    with b:
        kpi("ENROLLMENTS", format_number(enrollments),
            "Course registrations")

    with c:
        kpi("SUCCESS RATE", f"{success_rate:.1f}%",
            "Pass and Distinction outcomes")

    with d:
        kpi("AVERAGE ASSESSMENT", f"{avg_score:.1f}/100",
            "Based on available valid scores")

    st.write("")

    a, b, c = st.columns(3)

    with a:
        kpi("WITHDRAWALS", format_number(withdrawn),
            f"{withdrawal_rate:.1f}% of enrollments")

    with b:
        kpi("ASSESSMENT RECORDS",
            format_number(len(assessment_filtered)),
            "Valid scores between 0 and 100")

    with c:
        kpi("COURSE PRESENTATIONS",
            format_number(course_filtered["code_presentation"].nunique()),
            "In the selected view")

    left, right = st.columns(2)

    with left:
        heading("Student Outcome Distribution")

        outcome = (
            course_filtered["final_result"]
            .value_counts()
            .rename_axis("Outcome")
            .reset_index(name="Students")
        )

        fig = px.pie(
            outcome,
            names="Outcome",
            values="Students",
            hole=.58,
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        plot(fig, 340)

    with right:
        heading("Course Popularity")

        popularity = (
            course_filtered.groupby("code_module")["id_student"]
            .nunique()
            .reset_index(name="Students")
            .sort_values("Students", ascending=True)
        )

        fig = px.bar(
            popularity,
            x="Students",
            y="code_module",
            orientation="h",
            text="Students",
            color="Students",
            color_continuous_scale="Blues"
        )
        fig.update_layout(coloraxis_showscale=False)
        plot(fig, 340)

    heading("Learning Activity Trend",
            "Overall platform activity across the dataset. This chart is not course-filtered.")

    if not daily.empty:
        fig = px.area(
            daily.sort_values("date"),
            x="date",
            y="sum_click",
            labels={"date": "Day", "sum_click": "Total clicks"}
        )
        fig.update_traces(line=dict(width=2))
        plot(fig, 350)

# =========================================================
# COURSE INSIGHTS
# =========================================================

elif page == "Course Insights":

    hero(
        "Course Insights",
        "Compare participation, enrollment and academic outcomes across courses."
    )

    popularity = (
        course_filtered.groupby(
            ["code_module", "code_presentation"]
        )["id_student"]
        .nunique()
        .reset_index(name="Students")
    )

    left, right = st.columns(2)

    with left:
        heading("Students by Course")

        fig = px.bar(
            popularity.groupby("code_module", as_index=False)["Students"].sum(),
            x="code_module",
            y="Students",
            color="Students",
            color_continuous_scale="Blues"
        )
        fig.update_layout(coloraxis_showscale=False)
        plot(fig)

    with right:
        heading("Students by Presentation")

        fig = px.bar(
            popularity,
            x="code_presentation",
            y="Students",
            color="code_module",
            barmode="group"
        )
        plot(fig)

    heading("Course-Level Outcome Comparison")

    outcomes = (
        course_filtered.groupby(
            ["code_module", "final_result"]
        )["id_student"]
        .nunique()
        .reset_index(name="Students")
    )

    fig = px.bar(
        outcomes,
        x="code_module",
        y="Students",
        color="final_result",
        barmode="stack"
    )
    plot(fig)

    st.dataframe(popularity, use_container_width=True, hide_index=True)

# =========================================================
# STUDENT PERFORMANCE
# =========================================================

elif page == "Student Performance":

    hero(
        "Student Performance",
        "Explore academic outcomes and assessment performance."
    )

    a, b, c = st.columns(3)

    with a:
        kpi("AVERAGE SCORE", f"{avg_score:.2f}", "Out of 100")

    with b:
        kpi("HIGHEST SCORE",
            f"{assessment_filtered['score'].max():.1f}"
            if not assessment_filtered.empty else "N/A",
            "Highest recorded score")

    with c:
        kpi("SCORED RECORDS",
            format_number(len(assessment_filtered)),
            "Valid assessment submissions")

    left, right = st.columns(2)

    with left:
        heading("Assessment Score Distribution")

        if not assessment_filtered.empty:
            fig = px.histogram(
                assessment_filtered,
                x="score",
                nbins=20,
                color_discrete_sequence=["#3478d4"]
            )
            plot(fig)
        else:
            st.info("No assessment records for this selection.")

    with right:
        heading("Average Score by Assessment Type")

        if not assessment_filtered.empty:
            by_type = (
                assessment_filtered.groupby("assessment_type")["score"]
                .mean()
                .reset_index(name="Average Score")
            )

            fig = px.bar(
                by_type,
                x="assessment_type",
                y="Average Score",
                color="Average Score",
                color_continuous_scale="Blues"
            )
            fig.update_layout(coloraxis_showscale=False)
            plot(fig)

    heading("Assessment Performance Details")

    if not assessment_filtered.empty:
        assessment_summary = (
            assessment_filtered.groupby(
                ["id_assessment", "assessment_type"]
            )["score"]
            .agg(["mean", "count", "min", "max"])
            .reset_index()
            .rename(columns={
                "mean": "Average Score",
                "count": "Submissions",
                "min": "Minimum Score",
                "max": "Maximum Score"
            })
        )

        st.dataframe(
            assessment_summary.round(2),
            use_container_width=True,
            hide_index=True
        )

# =========================================================
# ENGAGEMENT ANALYTICS
# =========================================================

elif page == "Engagement Analytics":

    hero(
        "Engagement Analytics",
        "Understand how students interact with online learning resources."
    )

    if not daily.empty:
        total_clicks = daily["sum_click"].sum()
        peak_day = daily.loc[daily["sum_click"].idxmax(), "date"]

        a, b = st.columns(2)

        with a:
            kpi("TOTAL PLATFORM CLICKS",
                format_number(total_clicks),
                "Across all course presentations")

        with b:
            kpi("PEAK ACTIVITY DAY",
                str(peak_day),
                "Day with the highest recorded clicks")

        heading("Daily Engagement Trend")

        fig = px.line(
            daily.sort_values("date"),
            x="date",
            y="sum_click",
            markers=True,
            labels={"date": "Day", "sum_click": "Clicks"}
        )
        plot(fig, 400)

    if not activity.empty:
        heading("Engagement by Learning Activity")

        fig = px.bar(
            activity.sort_values("sum_click", ascending=True),
            x="sum_click",
            y="activity_type",
            orientation="h",
            text="sum_click",
            color="sum_click",
            color_continuous_scale="Blues"
        )
        fig.update_layout(coloraxis_showscale=False)
        plot(fig, 400)

        st.dataframe(activity, use_container_width=True, hide_index=True)

# =========================================================
# AT-RISK MONITORING
# =========================================================

elif page == "At-Risk Monitoring":

    hero(
        "At-Risk Student Monitoring",
        "Review records flagged by the current engagement and academic outcome rules."
    )

    if risk.empty:
        st.info("No at-risk report found. Run main.py to generate it.")
    else:
        filtered_risk = risk.copy()

        if "code_module" in filtered_risk.columns:
            if selected_course != "All Courses":
                filtered_risk = filtered_risk[
                    filtered_risk["code_module"] == selected_course
                ]

        if selected_presentation != "All Presentations" and "code_presentation" in filtered_risk.columns:
            filtered_risk = filtered_risk[
                filtered_risk["code_presentation"] == selected_presentation
            ]

        reason_counts = (
            filtered_risk["risk_reason"]
            .fillna("Unspecified")
            .value_counts()
        ) if "risk_reason" in filtered_risk.columns else pd.Series(dtype=int)

        a, b = st.columns(2)

        with a:
            kpi("FLAGGED ENROLLMENT RECORDS",
                format_number(len(filtered_risk)),
                "Records matching current filters")

        with b:
            unique_risk = (
                filtered_risk["id_student"].nunique()
                if "id_student" in filtered_risk.columns else 0
            )
            kpi("UNIQUE FLAGGED STUDENTS",
                format_number(unique_risk),
                "Distinct student IDs")

        heading("Risk Indicator Distribution")

        if not reason_counts.empty:
            reason_df = reason_counts.rename_axis(
                "Risk Indicator"
            ).reset_index(name="Records")

            fig = px.bar(
                reason_df,
                x="Risk Indicator",
                y="Records",
                color="Records",
                color_continuous_scale="Blues"
            )
            fig.update_layout(coloraxis_showscale=False)
            plot(fig)

        heading("Search and Review Student Records")

        search = st.text_input("Search by student ID")

        if search and "id_student" in filtered_risk.columns:
            filtered_risk = filtered_risk[
                filtered_risk["id_student"].astype(str).str.contains(
                    search, na=False
                )
            ]

        st.dataframe(
            filtered_risk,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇ Download At-Risk Report",
            filtered_risk.to_csv(index=False).encode("utf-8"),
            "at_risk_students_filtered.csv",
            "text/csv"
        )

    st.warning(
        "Risk flags are rule-based research indicators, not validated predictions "
        "of future student failure."
    )

# =========================================================
# DATA EXPLORER
# =========================================================

elif page == "Data Explorer":

    hero(
        "Data Explorer",
        "Inspect the underlying student, course and assessment records."
    )

    dataset_name = st.selectbox(
        "Choose dataset",
        [
            "Student Information",
            "Course Information",
            "Assessment Information",
            "Student Assessment Records",
            "At-Risk Records"
        ]
    )

    dataset_map = {
        "Student Information": course_filtered,
        "Course Information": courses,
        "Assessment Information": assessments,
        "Student Assessment Records": assessment_filtered,
        "At-Risk Records": risk
    }

    selected_data = dataset_map[dataset_name]

    a, b = st.columns(2)

    with a:
        kpi("ROWS", format_number(len(selected_data)), "Records")

    with b:
        kpi("COLUMNS", format_number(len(selected_data.columns)),
            "Data attributes")

    st.dataframe(
        selected_data.head(1000),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇ Export Selected Dataset",
        selected_data.to_csv(index=False).encode("utf-8"),
        "selected_dataset.csv",
        "text/csv"
    )

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    "<center style='color:#8795a8;font-size:12px'>"
    "EDUPULSE | ONLINE LEARNING PLATFORM ANALYZER | "
    "POWERED BY OULAD DATASET"
    "</center>",
    unsafe_allow_html=True
)
