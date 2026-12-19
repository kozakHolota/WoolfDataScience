import numpy as np
import pandas as pd


def apply_cuped(
    df: pd.DataFrame,
    metric_col: str,
    covariate_col: str,
    output_col: str = "y_cuped",
) -> tuple[pd.DataFrame, float]:
    """
    Застосовує метод CUPED для зменшення дисперсії цільової метрики.
    Повертає копію DataFrame із новою колонкою та розрахований коефіцієнт theta.
    """
    if metric_col not in df.columns or covariate_col not in df.columns:
        raise KeyError("Відсутня цільова колонка або колонка коваріати")

    result_df = df.copy()
    x = result_df[covariate_col].to_numpy(dtype=float)
    y = result_df[metric_col].to_numpy(dtype=float)

    var_x = np.var(x, ddof=1)
    if var_x == 0:
        theta = 0.0
    else:
        cov_xy = np.cov(x, y, ddof=1)[0, 1]
        theta = float(cov_xy / var_x)

    x_mean = np.mean(x)
    result_df[output_col] = y - theta * (x - x_mean)
    return result_df, theta


def trim_outliers(
    df: pd.DataFrame,
    metric_col: str,
    upper_percentile: float = 99.0,
    lower_percentile: float = 0.0,
) -> pd.DataFrame:
    """
    Жорстке обрізання викидів (Trimming): видаляє рядки поза межами вказаних перцентилів.
    Перцентилі рахуються по всій об'єднаній вибірці.
    """
    if not (0.0 <= lower_percentile < upper_percentile <= 100.0):
        raise ValueError("Некоректні межі перцентилів")

    lower_bound = np.percentile(df[metric_col], lower_percentile)
    upper_bound = np.percentile(df[metric_col], upper_percentile)

    mask = (df[metric_col] >= lower_bound) & (df[metric_col] <= upper_bound)
    return df[mask].copy()


def winsorize_metric(
    df: pd.DataFrame,
    metric_col: str,
    upper_percentile: float = 99.0,
    lower_percentile: float = 0.0,
    output_col: str | None = None,
) -> pd.DataFrame:
    """
    Вінзоризація (Capping): обмежує значення метрики межами перцентилів без видалення рядків.
    """
    if not (0.0 <= lower_percentile < upper_percentile <= 100.0):
        raise ValueError("Некоректні межі перцентилів")

    result_df = df.copy()
    target_col = output_col or f"{metric_col}_winsorized"

    lower_bound = np.percentile(result_df[metric_col], lower_percentile)
    upper_bound = np.percentile(result_df[metric_col], upper_percentile)

    result_df[target_col] = np.clip(result_df[metric_col], lower_bound, upper_bound)
    return result_df