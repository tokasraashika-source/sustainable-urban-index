from pathlib import Path
import pandas as pd

RAW_DATA_DIR = Path("data/raw")


def list_csv_files():
    if not RAW_DATA_DIR.exists():
        return []
    return sorted(RAW_DATA_DIR.glob("*.csv"))


def load_csv_file(file_path):
    return pd.read_csv(file_path)


def inspect_csv_files():
    inspection_results = []

    for file_path in list_csv_files():
        try:
            df = load_csv_file(file_path)
            inspection_results.append(
                {
                    "file_name": file_path.name,
                    "rows": df.shape[0],
                    "columns_count": df.shape[1],
                    "columns": list(df.columns),
                    "status": "loaded",
                }
            )
        except Exception as e:
            inspection_results.append(
                {
                    "file_name": file_path.name,
                    "rows": None,
                    "columns_count": None,
                    "columns": [],
                    "status": f"error: {e}",
                }
            )

    return inspection_results


def load_all_csvs():
    datasets = {}

    for file_path in list_csv_files():
        try:
            datasets[file_path.stem] = load_csv_file(file_path)
        except Exception:
            continue

    return datasets