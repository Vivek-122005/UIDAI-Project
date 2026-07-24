from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
FEATURES_DIR = BASE_DIR / "Data" / "features"
GITHUB_URL = "https://github.com/Vivek-122005/Aadhar-of-India-Analysis"

PALETTE = {
    "Enrolment": "#2563eb",
    "Demographic update": "#dc2626",
    "Biometric update": "#16a34a",
    "Bar": "#2563eb",
}


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    national = pd.read_csv(FEATURES_DIR / "task1_national_trends.csv")
    state = pd.read_csv(FEATURES_DIR / "task2_state_lifecycle.csv")
    district = pd.read_csv(FEATURES_DIR / "task3_district_maturity.csv")

    national["period"] = pd.to_datetime(
        national["year"].astype(str) + "-" + national["month"].astype(str).str.zfill(2)
    )
    return national, state, district


def compact_number(value: float) -> str:
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:,.0f}"


def pct(value: float) -> str:
    return f"{value:.2f}%"


st.set_page_config(
    page_title="Aadhaar Lifecycle Intelligence",
    layout="wide",
)

st.markdown(
    """
    <style>
        :root {
            color-scheme: dark;
        }
        .block-container {
            padding-top: 2.5rem;
            padding-bottom: 2rem;
            max-width: 1180px;
        }
        [data-testid="stMetric"] {
            background: #111827;
            border: 1px solid #374151;
            border-radius: 8px;
            padding: 1rem;
        }
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p,
        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] div {
            color: #f9fafb;
        }
        [data-testid="stMetricLabel"] p {
            font-size: 0.9rem;
            white-space: nowrap;
        }
        [data-testid="stMetricValue"] div {
            font-size: 2rem;
            line-height: 1.15;
            overflow: visible;
            text-overflow: clip;
            white-space: nowrap;
        }
        [data-testid="stMetricDelta"],
        [data-testid="stMetricDelta"] div {
            color: #86efac;
        }
        h1, h2, h3 {
            letter-spacing: 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

national_df, state_df, district_df = load_data()

activity_total = national_df["total_aadhaar_activity"].sum()
bio_share = national_df["total_bio_updates"].sum() / activity_total * 100
peak_bio_row = national_df.loc[national_df["pct_bio_update"].idxmax()]
top_state = state_df.loc[state_df["total_aadhaar_activity"].idxmax()]
top_stress = district_df.sort_values("stress_score", ascending=False).head(6)
top_stress_state = top_stress["state_canonical"].mode().iat[0]
top_stress_count = int((top_stress["state_canonical"] == top_stress_state).sum())
bio_intensive_states = int((state_df["lifecycle_type"] == "Biometric-Intensive").sum())
west_bengal = state_df.loc[state_df["state_canonical"] == "WEST BENGAL"].iloc[0]
valid_states = state_df["state_canonical"].nunique()
district_count = district_df[["state_canonical", "district"]].drop_duplicates().shape[0]
peak_activity_row = national_df.loc[national_df["total_aadhaar_activity"].idxmax()]
maintenance_share = (
    national_df["total_demo_updates"].sum() + national_df["total_bio_updates"].sum()
) / activity_total * 100
top_volume_states = state_df.sort_values("total_aadhaar_activity", ascending=False).head(3)

st.title("Aadhaar Lifecycle Intelligence")
st.markdown(
    "A statistics-forward view of how Aadhaar activity shifted from enrolment to identity maintenance across India in 2025."
)

metric_cols = st.columns(4)
metric_cols[0].metric("Bio Share", pct(bio_share))
metric_cols[1].metric(
    "Peak Bio",
    pct(peak_bio_row["pct_bio_update"]),
    f"{int(peak_bio_row['year'])}-{int(peak_bio_row['month']):02d}",
)
metric_cols[2].metric(
    "Top State",
    compact_number(top_state["total_aadhaar_activity"]),
    top_state["state_canonical"].title(),
)
metric_cols[3].metric(
    "Stress Top 6",
    f"{top_stress_count}/6",
    top_stress_state.title(),
)

st.markdown("## Executive Takeaways")
takeaway_cols = st.columns([1, 1])
with takeaway_cols[0]:
    st.markdown(
        f"""
        - **Biometric updates now drive the system:** **{pct(bio_share)}** of all processed Aadhaar activity.
        - **April-June was the biometric surge window:** each month crossed **80%** biometric share.
        - **State coverage is broad:** analysis spans **{valid_states} states/UTs** and **{district_count:,} districts**.
        """
    )
with takeaway_cols[1]:
    st.markdown(
        f"""
        - **Most states are update-led:** **{bio_intensive_states}/{valid_states}** states/UTs are biometric-intensive.
        - **West Bengal is the key outlier:** **{pct(west_bengal['pct_demo_update'])}** of activity came from demographic updates.
        """
    )

st.markdown("## National Activity Mix")

trend_df = national_df[
    ["period", "pct_enrolment", "pct_demo_update", "pct_bio_update"]
].rename(
    columns={
        "pct_enrolment": "Enrolment",
        "pct_demo_update": "Demographic update",
        "pct_bio_update": "Biometric update",
    }
)
trend_long = trend_df.melt(
    id_vars="period", var_name="Activity type", value_name="Share of activity"
)

trend_fig = px.line(
    trend_long,
    x="period",
    y="Share of activity",
    color="Activity type",
    markers=True,
    color_discrete_map=PALETTE,
)
trend_fig.update_layout(
    height=430,
    margin=dict(l=10, r=10, t=20, b=10),
    xaxis_title="Month",
    yaxis_title="Share of monthly activity (%)",
    legend_title_text="",
    hovermode="x unified",
)
trend_fig.update_yaxes(ticksuffix="%")
st.plotly_chart(trend_fig, use_container_width=True)
st.info(
    "Biometric updates became the dominant activity type in April-June 2025, peaking at "
    f"{pct(peak_bio_row['pct_bio_update'])} in April. The data has no processed August records, "
    "so the line intentionally skips from July to September."
)

st.markdown("## Top States by Aadhaar Activity")

top_states = state_df.sort_values("total_aadhaar_activity", ascending=False).head(10).copy()
top_states["activity_millions"] = top_states["total_aadhaar_activity"] / 1_000_000

state_fig = go.Figure(
    data=[
        go.Bar(
            x=top_states["activity_millions"],
            y=top_states["state_canonical"].str.title(),
            orientation="h",
            marker_color=PALETTE["Bar"],
            text=top_states["activity_millions"].map(lambda value: f"{value:.2f}M"),
            textposition="outside",
            customdata=top_states[
                ["pct_enrolment", "pct_demo_update", "pct_bio_update"]
            ].round(2),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Activity: %{x:.2f}M<br>"
                "Enrolment: %{customdata[0]:.2f}%<br>"
                "Demographic update: %{customdata[1]:.2f}%<br>"
                "Biometric update: %{customdata[2]:.2f}%"
                "<extra></extra>"
            ),
        )
    ]
)
state_fig.update_layout(
    height=480,
    margin=dict(l=10, r=35, t=20, b=10),
    xaxis_title="Total Aadhaar activity (millions)",
    yaxis_title="",
)
state_fig.update_yaxes(autorange="reversed")
st.plotly_chart(state_fig, use_container_width=True)
st.info(
    f"{top_state['state_canonical'].title()} led the dataset with "
    f"{compact_number(top_state['total_aadhaar_activity'])} transactions. West Bengal stands out in the top-volume group because "
    "demographic updates, not biometrics, account for the largest share of its activity."
)

st.markdown("## Analysis Output Summary")
summary_cols = st.columns(2)
with summary_cols[0]:
    st.markdown("### What the Data Shows")
    st.markdown(
        f"""
        1. **Aadhaar activity is maintenance-led:** updates make up **{pct(maintenance_share)}** of all processed activity, while enrolments account for **{pct(100 - maintenance_share)}**.
        2. **Biometric updates are the main workload:** biometric activity contributes **{pct(bio_share)}** overall, the largest share among all three activity types.
        3. **The strongest biometric surge happened in April 2025:** biometric share reached **{pct(peak_bio_row['pct_bio_update'])}**, then stayed above **80%** through June.
        4. **National activity peaked in {int(peak_activity_row['year'])}-{int(peak_activity_row['month']):02d}:** the month recorded **{compact_number(peak_activity_row['total_aadhaar_activity'])}** total transactions.
        5. **Top-volume states are concentrated:** {", ".join(top_volume_states["state_canonical"].str.title())} together represent the biggest state-level demand centers in the dataset.
        """
    )

with summary_cols[1]:
    st.markdown("### Why It Matters")
    st.markdown(
        f"""
        1. **Operations should be designed for updates, not only new enrolments:** the data shows mature identity maintenance is now the dominant workload.
        2. **Capacity planning needs seasonal awareness:** April-June biometric spikes can create queue pressure if centers are staffed using flat monthly assumptions.
        3. **State strategies should differ:** West Bengal's **{pct(west_bengal['pct_demo_update'])}** demographic-update share points to a different service mix than biometric-heavy states.
        4. **District stress is highly localized:** the top **6** stress districts are all in Maharashtra, making it a clear priority region for surge planning.
        5. **The analysis creates a deployable decision layer:** monthly trends, state profiles, and district stress rankings convert raw CSV activity logs into operational signals.
        """
    )

st.divider()
st.caption(
    "Tech stack: Python, pandas, Streamlit, Plotly. "
    f"GitHub: [{GITHUB_URL}]({GITHUB_URL})"
)
