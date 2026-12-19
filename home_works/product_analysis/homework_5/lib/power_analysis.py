import numpy as np
from scipy import stats


def calculate_mde_proportions(
    baseline_cr: float,
    n_per_group: int,
    alpha: float = 0.05,
    power: float = 0.80,
    relative: bool = True,
) -> float:
    """
    Розраховує Minimum Detectable Effect (MDE) для бінарної метрики (конверсії)
    при фіксованому розмірі вибірки на групу (n_per_group).

    Якщо relative=True, повертає відносний приріст (наприклад, 0.10 для +10%).
    Якщо relative=False, повертає абсолютну різницю у відсоткових пунктах.
    """
    if not (0.0 < baseline_cr < 1.0):
        raise ValueError("baseline_cr має бути строго в межах (0, 1)")
    if n_per_group <= 0:
        raise ValueError("n_per_group має бути більше 0")
    if not (0.0 < alpha < 1.0) or not (0.0 < power < 1.0):
        raise ValueError("alpha та power мають бути в межах (0, 1)")

    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_beta = stats.norm.ppf(power)

    # Стандартна похибка при нульовій гіпотезі (p1 = p2 = baseline_cr)
    se = np.sqrt(2 * baseline_cr * (1 - baseline_cr) / n_per_group)
    mde_abs = (z_alpha + z_beta) * se

    if relative:
        return float(mde_abs / baseline_cr)
    return float(mde_abs)


def calculate_mde_continuous(
    std_dev: float,
    n_per_group: int,
    baseline_mean: float | None = None,
    alpha: float = 0.05,
    power: float = 0.80,
    relative: bool = False,
) -> float:
    """
    Розраховує Minimum Detectable Effect (MDE) для неперервної метрики (ARPU, час перегляду, CUPED).
    Підходить для оцінки того, наскільки зменшився MDE після застосування CUPED або Winsorizing.
    """
    if std_dev <= 0:
        raise ValueError("std_dev має бути більше 0")
    if n_per_group <= 0:
        raise ValueError("n_per_group має бути більше 0")
    if not (0.0 < alpha < 1.0) or not (0.0 < power < 1.0):
        raise ValueError("alpha та power мають бути в межах (0, 1)")

    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_beta = stats.norm.ppf(power)

    se = std_dev * np.sqrt(2 / n_per_group)
    mde_abs = (z_alpha + z_beta) * se

    if relative:
        if baseline_mean is None or baseline_mean == 0:
            raise ValueError(
                "Для розрахунку відносного MDE потрібно передати ненульовий baseline_mean"
            )
        return float(mde_abs / baseline_mean)
    return float(mde_abs)

import numpy as np
from scipy import stats


def calculate_sample_size_proportions(
    baseline_cr: float,
    mde: float,
    alpha: float = 0.05,
    power: float = 0.80,
    relative: bool = False,
    two_sided: bool = True,
) -> int:
    """
    Розраховує необхідний розмір вибірки на ОДНУ групу (n_per_group) для біноміальної метрики
    (конверсії або Retention).

    Параметри:
    - baseline_cr: базова конверсія у частках, наприклад 0.41 (41%).
    - mde: мінімальний очікуваний ефект.
        Якщо relative=False (за замовчуванням) — абсолютна різниця (наприклад, 0.02 для +2 в.п.).
        Якщо relative=True — відносний приріст (наприклад, 0.0488 для +4.88%).
    - alpha: рівень значущості (помилка I роду), за замовчуванням 0.05.
    - power: статистична потужність (1 - beta), за замовчуванням 0.80.
    - two_sided: True для двостороннього тесту (рекомендовано), False для одностороннього.

    Повертає ціле число користувачів на одну групу, округлене вгору (math.ceil).
    """
    if not (0.0 < baseline_cr < 1.0):
        raise ValueError("baseline_cr має бути строго в межах (0, 1)")
    if mde <= 0:
        raise ValueError("mde має бути більше 0")
    if not (0.0 < alpha < 1.0) or not (0.0 < power < 1.0):
        raise ValueError("alpha та power мають бути в межах (0, 1)")

    p1 = baseline_cr
    p2 = p1 * (1 + mde) if relative else p1 + mde

    if not (0.0 < p2 < 1.0):
        raise ValueError(f"Очікувана конверсія p2={p2:.4f} має бути строго в межах (0, 1)")

    z_alpha = stats.norm.ppf(1 - alpha / 2) if two_sided else stats.norm.ppf(1 - alpha)
    z_beta = stats.norm.ppf(power)

    # Класична формула з урахуванням різних дисперсій у групах A та B
    variance_term = p1 * (1 - p1) + p2 * (1 - p2)
    n_per_group = ((z_alpha + z_beta) ** 2 * variance_term) / ((p2 - p1) ** 2)

    return int(np.ceil(n_per_group))