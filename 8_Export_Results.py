import streamlit as st
from src.data_loader import load_all_csvs
from src.preprocessing import preprocess_all_datasets, build_master_dataset
from src.scoring import calculate_weighted_index, calculate_adaptive_index

st.set_page_config(page_title="Export Results", page_icon="📥", layout="wide")

st.title("Export Results")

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

st.subheader("Download Master Dataset")
master_csv = master_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Master Dataset CSV",
    data=master_csv,
    file_name="master_sdg_dataset.csv",
    mime="text/csv",
)

st.subheader("Download Standard Ranking Results")
standard_csv = standard_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Standard Rankings CSV",
    data=standard_csv,
    file_name="standard_sustainability_rankings.csv",
    mime="text/csv",
)

st.subheader("Download Adaptive Ranking Results")
adaptive_csv = comparison_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Adaptive Rankings CSV",
    data=adaptive_csv,
    file_name="adaptive_sustainability_rankings.csv",
    mime="text/csv",
)