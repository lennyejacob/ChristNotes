import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# CHRISTNOTES - Study Material Sharing Analytics Dashboard
# Synthetic demonstration data; no real student records.
# ---------------------------------------------------------

st.set_page_config(
    page_title="CHRISTNOTES | Analytics",
    page_icon="📚",
    layout="wide"
)

st.title("CHRISTNOTES")
st.caption("Study Material Sharing Analytics | Synthetic demonstration data")

DATA_FILE = "christnotes_data.csv"


@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)
    data["upload_date"] = pd.to_datetime(data["upload_date"], errors="coerce")
    data["month"] = data["upload_date"].dt.to_period("M").astype(str)
    data["day_name"] = data["upload_date"].dt.day_name()
    data["month_number"] = data["upload_date"].dt.month
    data["is_exam_period"] = data["month_number"].isin([4, 5, 11])
    return data


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "Could not find christnotes_data.csv. Keep the CSV file in the same "
        "folder as app.py, then run the app again."
    )
    st.stop()

# ------------------------- SIDEBAR FILTERS -------------------------
st.sidebar.header("Dashboard Filters")
st.sidebar.caption("Filters apply to all four tabs.")

departments = sorted(df["department"].dropna().unique().tolist())
selected_departments = st.sidebar.multiselect(
    "Department", departments, default=departments
)

available_after_department = df[
    df["department"].isin(selected_departments)
] if selected_departments else df.iloc[0:0]

academic_years = sorted(
    available_after_department["academic_year"].dropna().unique().tolist()
)
selected_years = st.sidebar.multiselect(
    "Academic Year", academic_years, default=academic_years
)

available_after_year = available_after_department[
    available_after_department["academic_year"].isin(selected_years)
] if selected_years else available_after_department.iloc[0:0]

semesters = sorted(
    available_after_year["semester"].dropna().unique().tolist(),
    key=lambda x: int(x.split()[-1])
)
selected_semesters = st.sidebar.multiselect(
    "Semester", semesters, default=semesters
)

available_after_semester = available_after_year[
    available_after_year["semester"].isin(selected_semesters)
] if selected_semesters else available_after_year.iloc[0:0]

subjects = sorted(
    available_after_semester["subject"].dropna().unique().tolist()
)
selected_subjects = st.sidebar.multiselect(
    "Subject", subjects, default=subjects
)

resource_types = sorted(df["resource_type"].dropna().unique().tolist())
selected_types = st.sidebar.multiselect(
    "Resource Type", resource_types, default=resource_types
)

min_date = df["upload_date"].min().date()
max_date = df["upload_date"].max().date()
date_range = st.sidebar.date_input(
    "Upload Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = df[
    df["department"].isin(selected_departments)
    & df["academic_year"].isin(selected_years)
    & df["semester"].isin(selected_semesters)
    & df["subject"].isin(selected_subjects)
    & df["resource_type"].isin(selected_types)
    & (df["upload_date"].dt.date >= start_date)
    & (df["upload_date"].dt.date <= end_date)
].copy()

st.sidebar.divider()
st.sidebar.caption("All records are synthetic and created for this academic project.")

if filtered.empty:
    st.warning("No records match the selected filters. Try changing or clearing some filters.")
    st.stop()

# ------------------------- HELPER FUNCTIONS -------------------------
def show_chart(fig):
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def percentage(part, whole):
    return (part / whole * 100) if whole else 0


def safe_change(current, previous):
    if previous == 0:
        return None
    return ((current - previous) / previous) * 100


# ------------------------- TABS -------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "Overview",
    "Department Analytics",
    "Subject & Semester Analytics",
    "Trends & Insights"
])

# ========================= TAB 1: OVERVIEW =========================
with tab1:
    st.subheader("Platform Overview")
    st.write("A snapshot of study-material sharing activity across the selected data.")

    total_resources = len(filtered)
    total_contributors = filtered["contributor_id"].nunique()
    total_departments = filtered["department"].nunique()
    total_subjects = filtered["subject"].nunique()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Resources Shared", f"{total_resources:,}")
    c2.metric("Student Contributors", f"{total_contributors:,}")
    c3.metric("Departments", f"{total_departments:,}")
    c4.metric("Subjects Covered", f"{total_subjects:,}")

    left, right = st.columns(2)

    with left:
        st.markdown("**Monthly Sharing Activity**")
        monthly = filtered.groupby("month").size().sort_index()
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(monthly.index, monthly.values, marker="o")
        ax.set_xlabel("Month")
        ax.set_ylabel("Number of resources")
        ax.tick_params(axis="x", rotation=60)
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        show_chart(fig)

    with right:
        st.markdown("**Resources by Type**")
        type_counts = filtered["resource_type"].value_counts()
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.pie(
            type_counts.values,
            labels=type_counts.index,
            autopct="%1.1f%%",
            startangle=90
        )
        ax.axis("equal")
        fig.tight_layout()
        show_chart(fig)

    st.markdown("**Department-wise Contributions**")
    dept_counts = filtered["department"].value_counts().sort_values()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(dept_counts.index, dept_counts.values)
    ax.set_xlabel("Number of resources")
    ax.set_ylabel("Department")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    show_chart(fig)

    st.markdown("**Monthly Activity Summary**")
    summary = monthly.rename("resources_shared").reset_index()
    summary.columns = ["Month", "Resources Shared"]
    st.dataframe(summary, use_container_width=True, hide_index=True)


# ====================== TAB 2: DEPARTMENT ANALYTICS ======================
with tab2:
    st.subheader("Department Analytics")
    st.write("Compare contribution levels and resource-sharing patterns across departments.")

    dept_summary = (
        filtered.groupby("department")
        .agg(
            resources_shared=("resource_id", "count"),
            contributors=("contributor_id", "nunique"),
            subjects=("subject", "nunique")
        )
        .sort_values("resources_shared", ascending=False)
    )

    left, right = st.columns(2)

    with left:
        st.markdown("**Resources Shared by Department**")
        fig, ax = plt.subplots(figsize=(8, 5))
        plot_data = dept_summary["resources_shared"].sort_values()
        ax.barh(plot_data.index, plot_data.values)
        ax.set_xlabel("Number of resources")
        ax.grid(axis="x", alpha=0.3)
        fig.tight_layout()
        show_chart(fig)

    with right:
        st.markdown("**Resource Type Mix by Department**")
        type_by_dept = pd.crosstab(filtered["department"], filtered["resource_type"])
        fig, ax = plt.subplots(figsize=(8, 5))
        type_by_dept.plot(kind="bar", stacked=True, ax=ax)
        ax.set_xlabel("Department")
        ax.set_ylabel("Number of resources")
        ax.tick_params(axis="x", rotation=35)
        ax.legend(title="Resource type", bbox_to_anchor=(1.02, 1), loc="upper left")
        fig.tight_layout()
        show_chart(fig)

    st.markdown("**Department Contribution Summary**")
    display_dept = dept_summary.reset_index()
    display_dept.columns = ["Department", "Resources Shared", "Contributors", "Subjects Covered"]
    st.dataframe(display_dept, use_container_width=True, hide_index=True)

    if not dept_summary.empty:
        top_dept = dept_summary.index[0]
        top_count = int(dept_summary.iloc[0]["resources_shared"])
        st.info(
            f"{top_dept} has the highest number of shared resources in the "
            f"currently selected data ({top_count:,} resources)."
        )


# ================= TAB 3: SUBJECT & SEMESTER ANALYTICS =================
with tab3:
    st.subheader("Subject & Semester Analytics")
    st.write("Explore how the available study materials are distributed across subjects and semesters.")

    left, right = st.columns(2)

    with left:
        st.markdown("**Top 10 Subjects by Resources Shared**")
        subject_counts = filtered["subject"].value_counts().head(10).sort_values()
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.barh(subject_counts.index, subject_counts.values)
        ax.set_xlabel("Number of resources")
        ax.grid(axis="x", alpha=0.3)
        fig.tight_layout()
        show_chart(fig)

    with right:
        st.markdown("**Resources by Semester**")
        semester_counts = filtered["semester"].value_counts()
        semester_counts = semester_counts.reindex(
            sorted(semester_counts.index, key=lambda x: int(x.split()[-1]))
        )
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(semester_counts.index, semester_counts.values)
        ax.set_xlabel("Semester")
        ax.set_ylabel("Number of resources")
        ax.grid(axis="y", alpha=0.3)
        fig.tight_layout()
        show_chart(fig)

    st.markdown("**Subject vs. Resource Type**")
    top_subject_names = filtered["subject"].value_counts().head(12).index
    heatmap_data = pd.crosstab(
        filtered.loc[filtered["subject"].isin(top_subject_names), "subject"],
        filtered.loc[filtered["subject"].isin(top_subject_names), "resource_type"]
    )
    if not heatmap_data.empty:
        fig, ax = plt.subplots(figsize=(10, 6))
        image = ax.imshow(heatmap_data.values, aspect="auto")
        ax.set_xticks(np.arange(len(heatmap_data.columns)))
        ax.set_xticklabels(heatmap_data.columns, rotation=30, ha="right")
        ax.set_yticks(np.arange(len(heatmap_data.index)))
        ax.set_yticklabels(heatmap_data.index)
        ax.set_xlabel("Resource Type")
        ax.set_ylabel("Subject")
        fig.colorbar(image, ax=ax, label="Number of resources")
        fig.tight_layout()
        show_chart(fig)

    st.markdown("**Semester-wise Subject Summary**")
    semester_subject = (
        filtered.groupby(["semester", "subject"])
        .size()
        .reset_index(name="Resources Shared")
        .sort_values(["semester", "Resources Shared"], ascending=[True, False])
    )
    st.dataframe(semester_subject, use_container_width=True, hide_index=True)


# ======================== TAB 4: TRENDS & INSIGHTS ========================
with tab4:
    st.subheader("Trends & Insights")
    st.write("Identify patterns in resource-sharing activity over time.")

    monthly_counts = filtered.groupby("month").size().sort_index()
    monthly_df = monthly_counts.reset_index()
    monthly_df.columns = ["month", "count"]

    if len(monthly_df) >= 2:
        latest_count = int(monthly_df.iloc[-1]["count"])
        previous_count = int(monthly_df.iloc[-2]["count"])
        change = safe_change(latest_count, previous_count)
    else:
        latest_count = int(monthly_df.iloc[-1]["count"]) if len(monthly_df) else 0
        previous_count = 0
        change = None

    a, b, c = st.columns(3)
    a.metric("Resources in Latest Month", f"{latest_count:,}")
    b.metric(
        "Change vs Previous Month",
        f"{change:+.1f}%" if change is not None else "Not available"
    )
    exam_share = percentage(filtered["is_exam_period"].sum(), len(filtered))
    c.metric("Exam-Period Share", f"{exam_share:.1f}%")

    left, right = st.columns(2)

    with left:
        st.markdown("**Monthly Sharing Trend**")
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(monthly_counts.index, monthly_counts.values, marker="o")
        ax.set_xlabel("Month")
        ax.set_ylabel("Resources shared")
        ax.tick_params(axis="x", rotation=60)
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        show_chart(fig)

    with right:
        st.markdown("**Weekday vs Weekend Activity**")
        day_order = [
            "Monday", "Tuesday", "Wednesday", "Thursday",
            "Friday", "Saturday", "Sunday"
        ]
        day_counts = filtered["day_name"].value_counts().reindex(day_order, fill_value=0)
        activity = pd.Series({
            "Weekdays": day_counts.iloc[:5].sum(),
            "Weekends": day_counts.iloc[5:].sum()
        })
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(activity.index, activity.values)
        ax.set_ylabel("Resources shared")
        ax.grid(axis="y", alpha=0.3)
        fig.tight_layout()
        show_chart(fig)

    st.markdown("**Automatically Generated Insights**")
    insights = []

    if not filtered.empty:
        top_dept = filtered["department"].value_counts().idxmax()
        dept_pct = percentage(
            int((filtered["department"] == top_dept).sum()), len(filtered)
        )
        insights.append(
            f"{top_dept} contributes the largest share of resources in the current "
            f"selection ({dept_pct:.1f}%)."
        )

        top_subject = filtered["subject"].value_counts().idxmax()
        subject_count = int((filtered["subject"] == top_subject).sum())
        insights.append(
            f"{top_subject} is the most represented subject, with {subject_count} resources."
        )

        top_type = filtered["resource_type"].value_counts().idxmax()
        type_pct = percentage(
            int((filtered["resource_type"] == top_type).sum()), len(filtered)
        )
        insights.append(
            f"{top_type} is the most common resource type ({type_pct:.1f}% of the selection)."
        )

        exam_count = int(filtered["is_exam_period"].sum())
        normal_count = len(filtered) - exam_count
        if exam_count > normal_count:
            insights.append(
                "More than half of the selected resources were shared during the "
                "designated exam-period months (April, May and November)."
            )
        else:
            insights.append(
                "Most selected resources were shared outside the designated "
                "exam-period months (April, May and November)."
            )

        busiest_month = filtered["month"].value_counts().idxmax()
        busiest_count = int(filtered["month"].value_counts().max())
        insights.append(
            f"{busiest_month} is the busiest month in the current selection "
            f"({busiest_count} resources)."
        )

    for item in insights:
        st.markdown(f"- {item}")

    st.caption(
        "Exam-period months are simulated assumptions for this project, not an "
        "official CHRIST University academic calendar."
    )

st.divider()
st.caption(
    "CHRISTNOTES is an academic demonstration dashboard. All records are synthetic "
    "and do not represent actual CHRIST University student activity."
)
