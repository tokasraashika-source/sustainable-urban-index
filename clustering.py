import pandas as pd
from sklearn.cluster import KMeans


def perform_clustering(df: pd.DataFrame, n_clusters: int = 3):
    df = df.copy()

    feature_cols = [
        col for col in df.columns
        if col not in ["State", "Rank", "Sustainability_Index"]
    ]

    data = df[feature_cols].fillna(0)

    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df["Cluster"] = kmeans.fit_predict(data)

    # Calculate average sustainability score for each cluster
    cluster_avg = (
        df.groupby("Cluster")["Sustainability_Index"]
        .mean()
        .sort_values(ascending=False)
    )

    # Assign meaningful labels based on average score
    cluster_order = list(cluster_avg.index)

    cluster_label_map = {}
    if len(cluster_order) >= 3:
        cluster_label_map[cluster_order[0]] = "High Sustainability"
        cluster_label_map[cluster_order[1]] = "Moderate Sustainability"
        cluster_label_map[cluster_order[2]] = "Needs Improvement"
    else:
        for i, cluster_id in enumerate(cluster_order):
            cluster_label_map[cluster_id] = f"Cluster {i+1}"

    df["Cluster_Label"] = df["Cluster"].map(cluster_label_map)

    return df