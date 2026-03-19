import streamlit as st
import pandas as pd
from src.data_loader import load_all_csvs
from src.preprocessing import preprocess_all_datasets, build_master_dataset
from src.scoring import (
    calculate_weighted_index,
    calculate_adaptive_index,
    DEFAULT_WEIGHTS,
)

st.set_page_config(page_title="Adaptive Index", page_icon="🧠", layout="wide")

st.title("Adaptive Sustainability Index")

raw_datasets = load_all_csvs()
cleaned_datasets = preprocess_all_datasets(raw_datasets)
master_df, merge_report_df = build_master_dataset(cleaned_datasets)

if master_df.empty:
    st.error("Master dataset could not be created.")
    st.stop()

standard_df = calculate_weighted_index(master_df)
adaptive_df, adaptive_weights = calculate_adaptive_index(master_df)

comparison_df = standard_df[["State", "Sustainability_Index", "Rank"]].merge(
    adaptive_df[["State", "Adaptive_Sustainability_Index", "Adaptive_Rank"]],
    on="State",
    how="inner"
)

comparison_df["Rank_Change"] = comparison_df["Rank"] - comparison_df["Adaptive_Rank"]
comparison_df = comparison_df.sort_values("Adaptive_Rank").reset_index(drop=True)

st.subheader("Fixed Weights vs Adaptive Weights")

weight_rows = []
for key, value in DEFAULT_WEIGHTS.items():
    if key in adaptive_weights:
        weight_rows.append({
            "Metric": key,
            "Fixed Weight": value,
            "Adaptive Weight": adaptive_weights[key]
        })

weights_df = pd.DataFrame(weight_rows)
st.dataframe(weights_df, use_container_width=True)

st.subheader("Comparison of Standard and Adaptive Index")
st.dataframe(comparison_df, use_container_width=True)

st.subheader("States with Biggest Rank Change")

rank_change_df = comparison_df.copy()
rank_change_df["Absolute_Rank_Change"] = rank_change_df["Rank_Change"].abs()
rank_change_df = rank_change_df.sort_values("Absolute_Rank_Change", ascending=False)

st.dataframe(
    rank_change_df[
        [
            "State",
            "Rank",
            "Adaptive_Rank",
            "Rank_Change",
            "Sustainability_Index",
            "Adaptive_Sustainability_Index",
        ]
    ].head(10),
    use_container_width=True,
)