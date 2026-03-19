from pathlib import Path
import pandas as pd


STATE_COLUMN_CANDIDATES = [
    "State",
    "STATE",
    "States",
    "State/UT",
    "State / UT",
    "UT",
    "Name of State/UT",
    "Name of State / UT",
]

TARGET_DATASETS = {
    "Composite Score": "Composite_Score",
    "SDG 1": "SDG1_No_Poverty",
    "SDG 2": "SDG2_Zero_Hunger",
    "SDG 3": "SDG3_Good_Health",
    "SDG 4": "SDG4_Quality_Education",
    "SDG 5": "SDG5_Gender_Equality",
    "SDG 6": "SDG6_Clean_Water",
    "SDG 7": "SDG7_Clean_Energy",
    "SDG 8": "SDG8_Decent_Work",
    "SDG 9": "SDG9_Industry_Innovation",
    "SDG 10": "SDG10_Reduced_Inequalities",
    "SDG 11": "SDG11_Sustainable_Cities",
    "SDG 12": "SDG12_Responsible_Consumption",
    "SDG 13": "SDG13_Climate_Action",
    "SDG 14": "SDG14_Life_Below_Water",
    "SDG 15": "SDG15_Life_On_Land",
    "SDG 16": "SDG16_Peace_Institutions",
}


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.replace("\n", " ", regex=False)
        .str.replace("\r", " ", regex=False)
        .str.replace("  ", " ", regex=False)
    )
    return df


def standardize_state_column(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    matched_col = None
    for candidate in STATE_COLUMN_CANDIDATES:
        if candidate in df.columns:
            matched_col = candidate
            break

    if matched_col is None:
        return df

    df = df.rename(columns={matched_col: "State"})
    df["State"] = df["State"].astype(str).str.strip()

    return df


def clean_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for col in df.columns:
        if col != "State":
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def preprocess_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = clean_column_names(df)
    df = standardize_state_column(df)
    df = clean_numeric_columns(df)
    return df


def preprocess_all_datasets(datasets: dict) -> dict:
    cleaned = {}
    for name, df in datasets.items():
        cleaned[name] = preprocess_dataframe(df)
    return cleaned


def detect_numeric_columns(df: pd.DataFrame) -> list:
    numeric_cols = []
    for col in df.columns:
        if col == "State":
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            numeric_cols.append(col)
    return numeric_cols


def detect_likely_score_column(df: pd.DataFrame):
    numeric_cols = detect_numeric_columns(df)

    if not numeric_cols:
        return None

    preferred_keywords = [
        "composite",
        "score",
        "index",
        "value",
        "overall",
        "sdg",
    ]

    for keyword in preferred_keywords:
        for col in numeric_cols:
            if keyword.lower() in col.lower():
                return col

    return numeric_cols[0]


def extract_state_score_dataframe(df: pd.DataFrame, output_score_name: str) -> pd.DataFrame:
    if "State" not in df.columns:
        return pd.DataFrame()

    score_col = detect_likely_score_column(df)
    if score_col is None:
        return pd.DataFrame()

    result = df[["State", score_col]].copy()
    result = result.rename(columns={score_col: output_score_name})
    result = result.dropna(subset=["State"])
    result["State"] = result["State"].astype(str).str.strip()

    return result


def build_master_dataset(cleaned_datasets: dict):
    merged_df = None
    merge_report = []

    for dataset_name, output_score_name in TARGET_DATASETS.items():
        if dataset_name not in cleaned_datasets:
            merge_report.append({
                "dataset": dataset_name,
                "status": "missing file"
            })
            continue

        df = cleaned_datasets[dataset_name]
        score_df = extract_state_score_dataframe(df, output_score_name)

        if score_df.empty:
            merge_report.append({
                "dataset": dataset_name,
                "status": "skipped",
                "reason": "State column or numeric score column not found"
            })
            continue

        if merged_df is None:
            merged_df = score_df
        else:
            merged_df = merged_df.merge(score_df, on="State", how="outer")

        merge_report.append({
            "dataset": dataset_name,
            "status": "merged",
            "rows": score_df.shape[0],
            "columns": list(score_df.columns)
        })

    if merged_df is None:
        merged_df = pd.DataFrame()

    if not merged_df.empty:
        merged_df = merged_df.sort_values("State").reset_index(drop=True)

        # Remove non-state rows
        merged_df = merged_df[
            ~merged_df["State"].isin(["Target", "India", "All India"])
        ]

    return merged_df, pd.DataFrame(merge_report)


def save_master_dataset(df: pd.DataFrame, output_path: str = "data/processed/master_sdg_dataset.csv") -> None:
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)