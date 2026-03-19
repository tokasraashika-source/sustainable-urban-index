import streamlit as st
import pandas as pd

from src.data_loader import load_all_csvs
from src.preprocessing import preprocess_all_datasets, build_master_dataset
from src.scoring import calculate_weighted_index, DEFAULT_WEIGHTS

st.set_page_config(page_title="Policy Impact Simulator", page_icon="🎛️", layout="wide")

st.title("Policy Impact Simulator")

raw_datasets = load_all_csvs()
cleaned_datasets = preprocess_all_datasets(raw_datasets)
master_df, merge_report_df = build_master_dataset(cleaned_datasets)

if master_df.empty:
    st.error("Master dataset could not be created.")
    st.stop()

baseline_df = calculate_weighted_index(master_df)

state_list = sorted(baseline_df["State"].dropna().unique())
selected_state = st.selectbox("Select a state", state_list)

selected_state_row = baseline_df[baseline_df["State"] == selected_state]

if selected_state_row.empty:
    st.error("Selected state not found.")
    st.stop()

selected_state_row = selected_state_row.iloc[0]

st.subheader("Current State Performance")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Current State", selected_state_row["State"])
with col2:
    st.metric("Current Rank", int(selected_state_row["Rank"]))
with col3:
    st.metric("Current Sustainability Index", f"{selected_state_row['Sustainability_Index']:.2f}")

st.subheader("Adjust Policy Indicators")

score_columns = [col for col in DEFAULT_WEIGHTS.keys() if col in baseline_df.columns]

simulated_row = selected_state_row.copy()

for col in score_columns:
    current_value = float(selected_state_row[col]) if pd.notna(selected_state_row[col]) else 0.0

    change_percent = st.slider(
        f"{col} change (%)",
        min_value=-20,
        max_value=20,
        value=0,
        step=1,
        key=col
    )

    new_value = current_value * (1 + change_percent / 100)
    simulated_row[col] = new_value

st.subheader("Simulated Indicator Values")

simulated_display_df = pd.DataFrame({
    "Indicator": score_columns,
    "Original Value": [selected_state_row[col] for col in score_columns],
    "Simulated Value": [simulated_row[col] for col in score_columns],
})

st.dataframe(simulated_display_df, use_container_width=True)

st.subheader("Simulated Impact")

simulated_df = baseline_df.copy()

for col in score_columns:
    simulated_df.loc[
        simulated_df["State"] == selected_state, col
    ] = simulated_row[col]

simulated_df = calculate_weighted_index(simulated_df)

new_state_row = simulated_df[simulated_df["State"] == selected_state].iloc[0]

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "New Sustainability Index",
        f"{new_state_row['Sustainability_Index']:.2f}",
        delta=f"{new_state_row['Sustainability_Index'] - selected_state_row['Sustainability_Index']:.2f}"
    )

with col2:
    st.metric(
        "New Rank",
        int(new_state_row["Rank"]),
        delta=int(selected_state_row["Rank"] - new_state_row["Rank"])
    )

with col3:
    st.metric(
        "Rank Change",
        int(selected_state_row["Rank"] - new_state_row["Rank"])
    )

st.subheader("Rank Comparison")

comparison_df = pd.DataFrame({
    "Metric": ["Original Rank", "Simulated Rank"],
    "Value": [selected_state_row["Rank"], new_state_row["Rank"]]
})

st.dataframe(comparison_df, use_container_width=True)