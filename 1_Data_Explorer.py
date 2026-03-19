import streamlit as st
import pandas as pd
from src.data_loader import inspect_csv_files, load_all_csvs
from src.preprocessing import (
    preprocess_all_datasets,
    detect_numeric_columns,
    detect_likely_score_column,
)

st.set_page_config(page_title="Data Explorer", page_icon="📊", layout="wide")

st.title("Data Explorer")

inspection_results = inspect_csv_files()
raw_datasets = load_all_csvs()
datasets = preprocess_all_datasets(raw_datasets)

if not inspection_results:
    st.warning("No CSV files found in data/raw")
    st.stop()

st.subheader("Available Files")

summary_rows = []
for item in inspection_results:
    file_key = item["file_name"].replace(".csv", "")
    df = datasets.get(file_key)

    state_found = False
    likely_score = None
    numeric_cols = []

    if df is not None:
        state_found = "State" in df.columns
        likely_score = detect_likely_score_column(df)
        numeric_cols = detect_numeric_columns(df)

    summary_rows.append(
        {
            "File Name": item["file_name"],
            "Status": item["status"],
            "Rows": item["rows"],
            "Columns Count": item["columns_count"],
            "State Column Found": state_found,
            "Likely Score Column": likely_score,
            "Numeric Columns": ", ".join(numeric_cols) if numeric_cols else "None",
        }
    )

summary_df = pd.DataFrame(summary_rows)
st.dataframe(summary_df, use_container_width=True)

st.subheader("Preview a Dataset")

dataset_names = list(datasets.keys())
selected_dataset = st.selectbox("Select a file to preview", dataset_names)

if selected_dataset:
    df = datasets[selected_dataset]
    numeric_cols = detect_numeric_columns(df)
    likely_score_col = detect_likely_score_column(df)

    col1, col2 = st.columns([2, 1])

    with col1:
        st.write(f"### Preview: {selected_dataset}")
        st.dataframe(df.head(20), use_container_width=True)

    with col2:
        st.write("### Shape")
        st.write(f"Rows: {df.shape[0]}")
        st.write(f"Columns: {df.shape[1]}")

        st.write("### Column Names")
        for col in df.columns:
            st.write(f"- {col}")

    st.write("### Detection Summary")
    st.write(f"**State column found:** {'Yes' if 'State' in df.columns else 'No'}")
    st.write(f"**Likely score column:** {likely_score_col if likely_score_col else 'Not detected'}")
    st.write(f"**Numeric columns:** {numeric_cols if numeric_cols else 'None'}")

    if "State" in df.columns:
        st.write("### Sample State Values")
        st.write(df["State"].dropna().unique()[:15])

    st.write("### Missing Values")
    missing_df = df.isnull().sum().reset_index()
    missing_df.columns = ["Column", "Missing Values"]
    st.dataframe(missing_df, use_container_width=True)

    st.write("### Data Types")
    dtype_df = pd.DataFrame({
        "Column": df.columns,
        "Data Type": [str(dtype) for dtype in df.dtypes]
    })
    st.dataframe(dtype_df, use_container_width=True)