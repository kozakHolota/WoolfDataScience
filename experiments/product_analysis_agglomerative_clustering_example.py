import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import StandardScaler

# 1. Приклад поведінкових ознак користувачів (тривалість сесії, частота, плейлисти)
rng = np.random.default_rng(42)
X_raw = np.vstack([
    rng.normal([8, 4, 1], [2, 1.5, 0.8], size=(30, 3)),    # випадкові слухачі
    rng.normal([45, 22, 12], [7, 4, 3], size=(30, 3)),     # залучені слухачі
    rng.normal([22, 11, 20], [5, 2.5, 4], size=(25, 3)),   # дослідники/куратори
])
df = pd.DataFrame(X_raw, columns=["avg_session_min", "sessions_per_mo", "playlists"])

# 2. Масштабування обов'язкове (інакше ознака з більшим діапазоном перетягне відстань)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df)

# 3. Побудова матриці об'єднань (Ward мінімізує внутрішньокластерну дисперсію)
Z = linkage(X_scaled, method="ward")

plt.figure(figsize=(10, 4))
dendrogram(Z, truncate_mode="lastp", p=15, leaf_rotation=90)
plt.axhline(y=10, color="r", linestyle="--", label="Поріг обрізання")
plt.title("Дендрограма (агломеративна кластеризація)")
plt.ylabel("Відстань (Ward)")
plt.legend()
plt.tight_layout()
plt.show()

# 4. Фінальні мітки кластерів з урахуванням порогу (distance_threshold)
model = AgglomerativeClustering(
    n_clusters=None,
    distance_threshold=10,
    metric="euclidean",
    linkage="ward",
)
df["cluster"] = model.fit_predict(X_scaled)

# 5. Інтерпретація сегментів у вихідних одиницях
summary = df.groupby("cluster").agg(
    users=("avg_session_min", "count"),
    session_mean=("avg_session_min", "mean"),
    freq_mean=("sessions_per_mo", "mean"),
    playlists_mean=("playlists", "mean"),
)
print(summary.round(1))