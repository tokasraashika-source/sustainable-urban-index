import streamlit as st
from src.data_loader import load_all_csvs
from src.preprocessing import preprocess_all_datasets, build_master_dataset
from src.scoring import calculate_weighted_index
from src.visuals import (
    plot_top_states_bar,
    plot_bottom_states_bar,
    plot_score_distribution,
)

st.set_page_config(page_title="State Rankings", page_icon="📈", layout="wide")

st.title("State Rankings Dashboard")

raw_datasets = load_all_csvs()
cleaned_datasets = preprocess_all_datasets(raw_datasets)
master_df, merge_report_df = build_master_dataset(cleaned_datasets)

if master_df.empty:
    st.error("Master dataset could not be created.")
    st.stop()

scored_df = calculate_weighted_index(master_df)

st.subheader("Ranked States")
st.dataframe(
    scored_df[["Rank", "State", "Sustainability_Index"]],
    use_container_width=True,
)

col1, col2 = st.columns(2)

with col1:
    top_n = st.slider("Top states to display", min_value=5, max_value=20, value=10)
    st.plotly_chart(plot_top_states_bar(scored_df, top_n=top_n), use_container_width=True)

with col2:
    bottom_n = st.slider("Bottom states to display", min_value=5, max_value=20, value=10)
    st.plotly_chart(plot_bottom_states_bar(scored_df, bottom_n=bottom_n), use_container_width=True)

st.plotly_chart(plot_score_distribution(scored_df), use_container_width=True)

st.subheader("Download Results")

csv = scored_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Ranking Results",
    data=csv,
    file_name="state_sustainability_rankings.csv",
    mime="text/csv",
)