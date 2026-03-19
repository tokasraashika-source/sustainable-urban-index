import pandas as pd


DEFAULT_WEIGHTS = {
    "Composite_Score": 1.0,
    "SDG1_No_Poverty": 1.0,
    "SDG2_Zero_Hunger": 1.0,
    "SDG3_Good_Health": 1.0,
    "SDG4_Quality_Education": 1.0,
    "SDG5_Gender_Equality": 1.0,
    "SDG6_Clean_Water": 1.0,
    "SDG7_Clean_Energy": 1.0,
    "SDG8_Decent_Work": 1.0,
    "SDG9_Industry_Innovation": 1.0,
    "SDG10_Reduced_Inequalities": 1.0,
    "SDG11_Sustainable_Cities": 1.0,
    "SDG12_Responsible_Consumption": 1.0,
    "SDG13_Climate_Action": 1.0,
    "SDG14_Life_Below_Water": 1.0,
    "SDG15_Life_On_Land": 1.0,
    "SDG16_Peace_Institutions": 1.0,
}


def get_available_score_columns(df: pd.DataFrame, weights: dict = DEFAULT_WEIGHTS):
    return [col for col in weights.keys() if col in df.columns]


def normalize_columns(df: pd.DataFrame, columns: list):
    df = df.copy()

    for col in columns:
        min_val = df[col].min()
        max_val = df[col].max()

        if pd.isna(min_val) or pd.isna(max_val) or max_val == min_val:
            df[col] = 0
        else:
            df[col] = (df[col] - min_val) / (max_val - min_val)

    return df


def calculate_weighted_index(df: pd.DataFrame, weights: dict = DEFAULT_WEIGHTS):
    df = df.copy()

    available_columns = get_available_score_columns(df, weights)

    if not available_columns:
        raise ValueError("No scoring columns found in dataset")

    normalized_df = normalize_columns(df, available_columns)

    total_weight = sum(weights[col] for col in available_columns)
    if total_weight == 0:
        raise ValueError("Total weight cannot be zero")

    score = 0
    for col in available_columns:
        normalized_weight = weights[col] / total_weight
        score += normalized_df[col].fillna(0) * normalized_weight

    df["Sustainability_Index"] = score
    df = df.sort_values("Sustainability_Index", ascending=False).reset_index(drop=True)
    df["Rank"] = df.index + 1

    return df


def calculate_adaptive_weights(df: pd.DataFrame, weights: dict = DEFAULT_WEIGHTS):
    available_columns = get_available_score_columns(df, weights)

    if not available_columns:
        raise ValueError("No scoring columns found in dataset")

    normalized_df = normalize_columns(df, available_columns)

    variances = {}
    total_variance = 0

    for col in available_columns:
        variance = normalized_df[col].fillna(0).var()
        if pd.isna(variance):
            variance = 0
        variances[col] = variance
        total_variance += variance

    adaptive_weights = {}

    if total_variance == 0:
        equal_weight = 1 / len(available_columns)
        for col in available_columns:
            adaptive_weights[col] = equal_weight
    else:
        for col in available_columns:
            adaptive_weights[col] = variances[col] / total_variance

    return adaptive_weights


def calculate_adaptive_index(df: pd.DataFrame, weights: dict = DEFAULT_WEIGHTS):
    df = df.copy()

    available_columns = get_available_score_columns(df, weights)

    if not available_columns:
        raise ValueError("No scoring columns found in dataset")

    normalized_df = normalize_columns(df, available_columns)
    adaptive_weights = calculate_adaptive_weights(df, weights)

    score = 0
    for col in available_columns:
        score += normalized_df[col].fillna(0) * adaptive_weights[col]

    df["Adaptive_Sustainability_Index"] = score
    df = df.sort_values("Adaptive_Sustainability_Index", ascending=False).reset_index(drop=True)
    df["Adaptive_Rank"] = df.index + 1

    return df, adaptive_weights