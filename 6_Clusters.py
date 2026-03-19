import streamlit as st
import pandas as pd
import plotly.express as px

from src.data_loader import load_all_csvs
from src.preprocessing import preprocess_all_datasets, build_master_dataset
from src.scoring import calculate_weighted_index
from src.clustering import perform_clustering

st.set_page_config(page_title="Clusters", page_icon="🔬", layout="wide")

st.title("State Sustainability Clusters")

raw_datasets = load_all_csvs()
cleaned_datasets = preprocess_all_datasets(raw_datasets)
master_df, merge_report_df = build_master_dataset(cleaned_datasets)

if master_df.empty:
    st.error("Master dataset could not be created.")
    st.stop()

scored_df = calculate_weighted_index(master_df)
cluster_df = perform_clustering(scored_df)

st.subheader("Clustered States")

st.dataframe(
    cluster_df[["State", "Sustainability_Index", "Cluster", "Cluster_Label"]],
    use_container_width=True,
)

st.subheader("Cluster Distribution")

cluster_counts = (
    cluster_df["Cluster_Label"]
    .value_counts()
    .reset_index()
)
cluster_counts.columns = ["Cluster Label", "Number of States"]

fig = px.bar(
    cluster_counts,
    x="Cluster Label",
    y="Number of States",
    title="States per Sustainability Cluster",
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Cluster Visualization")

fig2 = px.scatter(
    cluster_df,
    x="Sustainability_Index",
    y="Rank",
    color="Cluster_Label",
    hover_name="State",
    title="State Clusters Based on Sustainability",
)

st.plotly_chart(fig2, use_container_width=True)

st.subheader("Cluster Summary")

summary_df = (
    cluster_df.groupby("Cluster_Label")["Sustainability_Index"]
    .agg(["count", "mean", "min", "max"])
    .reset_index()
)
summary_df.columns = [
    "Cluster Label",
    "Number of States",
    "Average Score",
    "Minimum Score",
    "Maximum Score",
]

st.dataframe(summary_df, use_container_width=True)