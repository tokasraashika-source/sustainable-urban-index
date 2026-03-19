import streamlit as st
import pandas as pd
import plotly.express as px

from src.data_loader import load_all_csvs
from src.preprocessing import preprocess_all_datasets, build_master_dataset
from src.scoring import calculate_weighted_index, DEFAULT_WEIGHTS

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

st.title("Sustainable Urbanization Dashboard")

# Load data
raw = load_all_csvs()
cleaned = preprocess_all_datasets(raw)
master_df, _ = build_master_dataset(cleaned)

if master_df.empty:
    st.error("No data available")
    st.stop()

scored_df = calculate_weighted_index(master_df)

# ===== KPI CARDS =====
st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total States", len(scored_df))

with col2:
    top_state = scored_df.iloc[0]["State"]
    st.metric("Top State", top_state)

with col3:
    bottom_state = scored_df.iloc[-1]["State"]
    st.metric("Lowest State", bottom_state)

with col4:
    avg_score = scored_df["Sustainability_Index"].mean()
    st.metric("Average Score", f"{avg_score:.2f}")

# ===== TOP STATES CHART =====
st.subheader("Top 10 States")

top_df = scored_df.head(10)

fig = px.bar(
    top_df,
    x="Sustainability_Index",
    y="State",
    orientation="h",
    title="Top Performing States"
)

st.plotly_chart(fig, use_container_width=True)

# ===== DISTRIBUTION + DONUT =====
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Score Distribution")

    fig2 = px.histogram(
        scored_df,
        x="Sustainability_Index",
        nbins=15,
        title="Distribution of Sustainability Scores"
    )

    st.plotly_chart(fig2, use_container_width=True)

with col_right:
    st.subheader("Indicator Coverage")

    available_weight_cols = [col for col in DEFAULT_WEIGHTS.keys() if col in scored_df.columns]

    weight_df = pd.DataFrame({
        "Indicator": available_weight_cols,
        "Weight": [DEFAULT_WEIGHTS[col] for col in available_weight_cols]
    })

    donut_fig = px.pie(
        weight_df,
        names="Indicator",
        values="Weight",
        hole=0.5,
        title="Default Indicator Weights"
    )

    st.plotly_chart(donut_fig, use_container_width=True)

# ===== STATE BREAKDOWN =====
st.subheader("State Indicator Breakdown")

state_list = sorted(scored_df["State"].dropna().unique())
selected_state = st.selectbox("Select a state for breakdown", state_list)

state_row = scored_df[scored_df["State"] == selected_state].iloc[0]

indicator_cols = [col for col in DEFAULT_WEIGHTS.keys() if col in scored_df.columns]

breakdown_df = pd.DataFrame({
    "Indicator": indicator_cols,
    "Score": [state_row[col] for col in indicator_cols]
})

fig3 = px.bar(
    breakdown_df,
    x="Indicator",
    y="Score",
    title=f"{selected_state} - SDG Indicator Scores",
    text="Score"
)

fig3.update_traces(texttemplate="%{text:.2f}", textposition="outside")
st.plotly_chart(fig3, use_container_width=True)
# ===== AUTOMATIC INSIGHTS =====
st.subheader("State Insights")

indicator_cols = [col for col in DEFAULT_WEIGHTS.keys() if col in scored_df.columns]

state_values = {col: state_row[col] for col in indicator_cols}

# Sort indicators
sorted_indicators = sorted(state_values.items(), key=lambda x: x[1], reverse=True)

top_strengths = sorted_indicators[:2]
weak_areas = sorted_indicators[-2:]

# Display strengths
st.markdown("### ✅ Strengths")
for name, value in top_strengths:
    st.write(f"{name}: {value:.2f}")

# Display weaknesses
st.markdown("### ⚠️ Weak Areas")
for name, value in weak_areas:
    st.write(f"{name}: {value:.2f}")

# Generate recommendation
weak_names = [w[0] for w in weak_areas]

if len(weak_names) >= 2:
    recommendation = f"""
    Focus on improving **{weak_names[0]}** and **{weak_names[1]}** 
    to significantly enhance overall sustainability performance.
    """
elif len(weak_names) == 1:
    recommendation = f"""
    Focus on improving **{weak_names[0]}** 
    to enhance sustainability performance.
    """
else:
    recommendation = "No weak indicators detected."

st.markdown("### 💡 Recommendation")
st.info(recommendation)
