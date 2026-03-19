import streamlit as st
import pandas as pd
from src.data_loader import load_all_csvs
from src.preprocessing import preprocess_all_datasets, build_master_dataset
from src.scoring import calculate_weighted_index
from src.visuals import plot_state_profile_bar

st.set_page_config(page_title="State Profile", page_icon="🏙️", layout="wide")

st.title("State Profile")

raw_datasets = load_all_csvs()
cleaned_datasets = preprocess_all_datasets(raw_datasets)
master_df, merge_report_df = build_master_dataset(cleaned_datasets)

if master_df.empty:
    st.error("Master dataset could not be created.")
    st.stop()

scored_df = calculate_weighted_index(master_df)

state_list = sorted(scored_df["State"].dropna().unique())
selected_state = st.selectbox("Select a state", state_list)

state_data = scored_df[scored_df["State"] == selected_state]

if state_data.empty:
    st.warning("No data found for selected state.")
    st.stop()

state_row = state_data.iloc[0]

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("State", state_row["State"])

with col2:
    st.metric("Rank", int(state_row["Rank"]))

with col3:
    st.metric("Sustainability Index", f"{state_row['Sustainability_Index']:.2f}")

st.subheader("Indicator Values")

display_df = pd.DataFrame({
    "Metric": [
        col for col in scored_df.columns
        if col not in ["State", "Sustainability_Index", "Rank"]
    ],
    "Value": [
        state_row[col] for col in scored_df.columns
        if col not in ["State", "Sustainability_Index", "Rank"]
    ]
})

st.dataframe(display_df, use_container_width=True)

st.plotly_chart(plot_state_profile_bar(state_row), use_container_width=True)

st.subheader("Comparison with Average")

avg_values = scored_df.drop(columns=["State", "Rank"]).mean(numeric_only=True)

comparison_rows = []
for metric in display_df["Metric"]:
    comparison_rows.append({
        "Metric": metric,
        "State Value": state_row[metric],
        "Average Value": avg_values.get(metric, None)
    })

comparison_df = pd.DataFrame(comparison_rows)
st.dataframe(comparison_df, use_container_width=True)