import numpy as np
import pandas as pd


def calculate_conversion_rate(conversions: int, total_users: int) -> float:
    """Розраховує конверсію (CR) у частках від 0 до 1."""
    if total_users <= 0:
        raise ValueError("total_users має бути більше 0")
    if conversions < 0 or conversions > total_users:
        raise ValueError("conversions має бути в межах [0, total_users]")
    return conversions / total_users


def calculate_arpu(total_revenue: float, total_users: int) -> float:
    """Average Revenue Per User (середній дохід на залученого користувача)."""
    if total_users <= 0:
        raise ValueError("total_users має бути більше 0")
    return total_revenue / total_users


def calculate_arppu(total_revenue: float, paying_users: int) -> float:
    """Average Revenue Per Paying User (середній дохід на платника)."""
    if paying_users <= 0:
        raise ValueError("paying_users має бути більше 0")
    return total_revenue / paying_users


def calculate_lift(control_val: float, treatment_val: float, relative: bool = True) -> float:
    """
    Розраховує приріст (Lift) тестової групи відносно контрольної.
    relative=True повертає відносний приріст (наприклад, 0.15 для +15%),
    relative=False повертає абсолютну різницю.
    """
    if not relative:
        return treatment_val - control_val
    if control_val == 0:
        raise ZeroDivisionError("Неможливо розрахувати відносний Lift при нульовому значенні в контролі")
    return (treatment_val - control_val) / control_val


def filter_triggered_users(df: pd.DataFrame, trigger_col: str) -> pd.DataFrame:
    """Обрізання вибірки за тригером (Triggered Analysis): залишає лише активованих користувачів."""
    if trigger_col not in df.columns:
        raise KeyError(f"Колонка '{trigger_col}' відсутня у DataFrame")
    return df[df[trigger_col].astype(bool)].copy()