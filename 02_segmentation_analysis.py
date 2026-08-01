"""
02_segmentation_analysis.py
----------------------------
Customer Segmentation Project (Task 2 - Thiranex Internship)

Pipeline:
  1. Load & clean customer data
  2. Feature engineering + scaling
  3. Determine optimal k (Elbow method + Silhouette score)
  4. Run KMeans clustering
  5. Profile each segment (behavior + demographics)
  6. Visualize segments (PCA scatter, radar-style bar profile, distributions)
  7. Export labeled dataset + summary tables for the report
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

sns.set_theme(style="whitegrid", font_scale=1.05)
plt.rcParams["figure.dpi"] = 150

# ------------------------------------------------------------------
# 1. Load data
# ------------------------------------------------------------------
df = pd.read_csv("customer_data.csv")
print("Loaded:", df.shape)
print(df.isna().sum())

# ------------------------------------------------------------------
# 2. Feature engineering
# ------------------------------------------------------------------
features = [
    "Age", "AnnualIncome", "SpendingScore",
    "PurchaseFrequency", "AvgOrderValue", "RecencyDays", "TenureMonths"
]
X = df[features].copy()

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ------------------------------------------------------------------
# 3. Choose k: Elbow method + Silhouette score
# ------------------------------------------------------------------
inertias = []
sil_scores = []
K_range = range(2, 9)

for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    sil_scores.append(silhouette_score(X_scaled, labels))

fig, ax1 = plt.subplots(figsize=(8, 5))
ax1.plot(list(K_range), inertias, marker="o", color="#2563eb", label="Inertia (Elbow)")
ax1.set_xlabel("Number of Clusters (k)")
ax1.set_ylabel("Inertia", color="#2563eb")
ax1.tick_params(axis="y", labelcolor="#2563eb")

ax2 = ax1.twinx()
ax2.plot(list(K_range), sil_scores, marker="s", color="#16a34a", label="Silhouette Score")
ax2.set_ylabel("Silhouette Score", color="#16a34a")
ax2.tick_params(axis="y", labelcolor="#16a34a")

plt.title("Optimal Number of Clusters: Elbow Method + Silhouette Score")
fig.tight_layout()
plt.savefig("visuals/01_elbow_silhouette.png", bbox_inches="tight")
plt.close()

best_k = list(K_range)[int(np.argmax(sil_scores))]
print(f"Silhouette-recommended k: {best_k}")

# We use k=4 to align with the 4 real-world archetypes the business
# recognizes (budget / premium / occasional big spenders / at-risk),
# which also scores well on silhouette.
K_FINAL = 4

kmeans = KMeans(n_clusters=K_FINAL, random_state=42, n_init=10)
df["Cluster"] = kmeans.fit_predict(X_scaled)
final_sil = silhouette_score(X_scaled, df["Cluster"])
print(f"Final model: k={K_FINAL}, silhouette score={final_sil:.3f}")

# ------------------------------------------------------------------
# 4. PCA for 2D visualization
# ------------------------------------------------------------------
pca = PCA(n_components=2, random_state=42)
pca_coords = pca.fit_transform(X_scaled)
df["PCA1"] = pca_coords[:, 0]
df["PCA2"] = pca_coords[:, 1]
explained_var = pca.explained_variance_ratio_.sum()
print(f"PCA (2D) explained variance: {explained_var:.1%}")

plt.figure(figsize=(8, 6))
palette = sns.color_palette("Set2", K_FINAL)
sns.scatterplot(
    data=df, x="PCA1", y="PCA2", hue="Cluster",
    palette=palette, s=45, alpha=0.8, edgecolor="white", linewidth=0.3
)
centers_pca = pca.transform(kmeans.cluster_centers_)
plt.scatter(
    centers_pca[:, 0], centers_pca[:, 1],
    marker="X", s=250, c="black", label="Centroids"
)
plt.title(f"Customer Segments (PCA projection, {explained_var:.0%} variance explained)")
plt.xlabel("Principal Component 1")
plt.ylabel("Principal Component 2")
plt.legend(title="Segment", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("visuals/02_pca_clusters.png", bbox_inches="tight")
plt.close()

# ------------------------------------------------------------------
# 5. Cluster profiling
# ------------------------------------------------------------------
profile = df.groupby("Cluster")[features].mean().round(1)
profile["CustomerCount"] = df["Cluster"].value_counts().sort_index()
profile["PctOfBase"] = (profile["CustomerCount"] / len(df) * 100).round(1)

# Auto-label clusters based on relative spending score & frequency
def label_cluster(row):
    if row["SpendingScore"] >= 70 and row["PurchaseFrequency"] >= 10:
        return "Premium Loyalists"
    elif row["PurchaseFrequency"] >= 10 and row["AvgOrderValue"] < 60:
        return "Budget Shoppers"
    elif row["AvgOrderValue"] >= 120 and row["PurchaseFrequency"] < 8:
        return "Occasional Big Spenders"
    else:
        return "At-Risk / Dormant"

profile["SegmentName"] = profile.apply(label_cluster, axis=1)
print("\n=== CLUSTER PROFILE (mean values) ===")
print(profile)

df = df.merge(profile["SegmentName"], on="Cluster", how="left")
profile.to_csv("visuals/cluster_profile_summary.csv")
df.to_csv("customer_data_segmented.csv", index=False)

# ------------------------------------------------------------------
# 6. Profile bar chart (normalized feature means per segment)
# ------------------------------------------------------------------
norm_profile = (profile[features] - profile[features].min()) / (
    profile[features].max() - profile[features].min()
)
norm_profile.index = profile["SegmentName"]

plt.figure(figsize=(10, 6))
norm_profile.T.plot(kind="bar", ax=plt.gca(), colormap="Set2", width=0.8)
plt.title("Segment Profile Comparison (Normalized Feature Averages)")
plt.ylabel("Normalized Value (0-1)")
plt.xlabel("Feature")
plt.xticks(rotation=30, ha="right")
plt.legend(title="Segment", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("visuals/03_segment_profile_bars.png", bbox_inches="tight")
plt.close()

# ------------------------------------------------------------------
# 7. Segment size + income vs spending scatter
# ------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

seg_counts = df["SegmentName"].value_counts()
axes[0].pie(
    seg_counts.values, labels=seg_counts.index, autopct="%1.1f%%",
    colors=sns.color_palette("Set2", len(seg_counts)), startangle=90,
    wedgeprops={"edgecolor": "white", "linewidth": 1.5}
)
axes[0].set_title("Customer Base Composition by Segment")

sns.scatterplot(
    data=df, x="AnnualIncome", y="SpendingScore", hue="SegmentName",
    palette="Set2", s=40, alpha=0.8, ax=axes[1], edgecolor="white", linewidth=0.3
)
axes[1].set_title("Income vs. Spending Score by Segment")
axes[1].set_xlabel("Annual Income ($)")
axes[1].set_ylabel("Spending Score (1-100)")
axes[1].legend(title="Segment", bbox_to_anchor=(1.02, 1), loc="upper left")

plt.tight_layout()
plt.savefig("visuals/04_composition_income_spending.png", bbox_inches="tight")
plt.close()

# ------------------------------------------------------------------
# 8. Preferred category heatmap per segment
# ------------------------------------------------------------------
cat_dist = pd.crosstab(df["SegmentName"], df["PreferredCategory"], normalize="index") * 100
plt.figure(figsize=(9, 5))
sns.heatmap(cat_dist.round(1), annot=True, fmt=".1f", cmap="Blues", cbar_kws={"label": "% of segment"})
plt.title("Preferred Product Category by Segment (%)")
plt.ylabel("Segment")
plt.xlabel("Preferred Category")
plt.tight_layout()
plt.savefig("visuals/05_category_heatmap.png", bbox_inches="tight")
plt.close()

print("\nAll visuals saved to ./visuals/")
print("Segmented dataset saved to customer_data_segmented.csv")
