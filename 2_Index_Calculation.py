import streamlit as st
from src.data_loader import load_all_csvs
from src.preprocessing import preprocess_all_datasets, build_master_dataset
from src.scoring import calculate_weighted_index

st.set_page_config(page_title="Index Calculation", page_icon="🧮", layout="wide")

st.title("Sustainability Index Calculation")

raw_datasets = load_all_csvs()
cleaned_datasets = preprocess_all_datasets(raw_datasets)

master_df, merge_report_df = build_master_dataset(cleaned_datasets)

st.subheader("Merge Report")
st.dataframe(merge_report_df, use_container_width=True)

if master_df.empty:
    st.error("Master dataset could not be created.")
    st.stop()

st.subheader("Master Dataset")
st.dataframe(master_df, use_container_width=True)

scored_df = calculate_weighted_index(master_df)

st.subheader("Sustainability Index Results")

st.dataframe(scored_df, use_container_width=True)

st.subheader("Top 10 Sustainable States")

st.dataframe(
    scored_df[["Rank", "State", "Sustainability_Index"]].head(10),
    use_container_width=True,
)