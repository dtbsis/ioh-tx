"""
=============================================================================
EDA (Exploratory Data Analysis) - IOH Microwave Transport Network
Lombok & NTB Region
=============================================================================
Analisis eksplorasi data jaringan microwave IOH meliputi:
  1. Statistik deskriptif link & node
  2. Distribusi utilisasi, kapasitas, throughput
  3. Analisis topologi jaringan (degree, hub vs leaf)
  4. Analisis per-kabupaten & per-vendor
  5. Identifikasi link kritis & congestion hotspot
  6. Korelasi antar variabel
  7. Prediksi utilisasi dengan growth scenario
=============================================================================
"""

import pandas as pd
import numpy as np
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# ── Config ──────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "eda_output"
OUTPUT_DIR.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid", font_scale=1.1)
plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
    "font.family": "sans-serif",
})

COLORS = {
    "green": "#2ecc71",
    "blue": "#3498db",
    "yellow": "#f1c40f",
    "orange": "#e67e22",
    "red": "#e74c3c",
    "gray": "#95a5a6",
    "dark": "#2c3e50",
    "purple": "#9b59b6",
}

# ── 1. Load Data ────────────────────────────────────────────────────────────
print("=" * 70)
print("  IOH-TX NETWORK — EXPLORATORY DATA ANALYSIS")
print("=" * 70)

# CSV: decongestion priority report
df_csv = pd.read_csv(BASE_DIR / "decongestion_priority_report.csv")

# JSON: network topology
with open(BASE_DIR / "_embed_data.json", "r") as f:
    net_data = json.load(f)

df_nodes = pd.DataFrame(net_data["nodes"])
df_edges = pd.DataFrame(net_data["edges"])

# ── 2. Data Overview ────────────────────────────────────────────────────────
print("\n" + "─" * 70)
print("  SECTION 1: DATA OVERVIEW")
print("─" * 70)

print(f"\n📊 Decongestion Priority Report:")
print(f"   Rows    : {len(df_csv):,}")
print(f"   Columns : {len(df_csv.columns)}")
print(f"   Columns : {list(df_csv.columns)}")

print(f"\n📊 Network Topology:")
print(f"   Nodes   : {len(df_nodes):,}")
print(f"   Edges   : {len(df_edges):,}")

# Unique links in CSV
unique_links = df_csv["link_id"].nunique()
unique_src = df_csv["src_node"].nunique()
unique_dst = df_csv["dst_node"].nunique()
print(f"\n📊 Unique entities in CSV:")
print(f"   Unique links     : {unique_links}")
print(f"   Unique src_nodes : {unique_src}")
print(f"   Unique dst_nodes : {unique_dst}")

# ── 3. Descriptive Statistics ───────────────────────────────────────────────
print("\n" + "─" * 70)
print("  SECTION 2: DESCRIPTIVE STATISTICS")
print("─" * 70)

# CSV stats
numeric_cols_csv = ["cap", "thp", "util", "peak", "leaf_degree",
                    "predicted_peak", "predicted_util", "headroom_mbps"]
print("\n--- Decongestion Priority Report ---")
print(df_csv[numeric_cols_csv].describe().round(2).to_string())

# Edge stats
numeric_cols_edges = ["capacity", "throughput", "utilization"]
print("\n--- Network Edges (Topology) ---")
print(df_edges[numeric_cols_edges].describe().round(2).to_string())

# Node stats
print("\n--- Network Nodes ---")
print(f"   Nodes with ETH data : {df_nodes['has_eth_data'].sum()} / {len(df_nodes)}")
print(f"   Connections (degree) stats:")
print(df_nodes["connections"].describe().round(2).to_string())

# ── 4. Missing Values ──────────────────────────────────────────────────────
print("\n" + "─" * 70)
print("  SECTION 3: MISSING VALUES")
print("─" * 70)

print("\n--- CSV ---")
csv_missing = df_csv.isnull().sum()
print(csv_missing[csv_missing > 0].to_string() if csv_missing.sum() > 0 else "   No missing values")

print("\n--- Nodes ---")
node_missing = df_nodes.isnull().sum()
print(node_missing[node_missing > 0].to_string() if node_missing.sum() > 0 else "   No missing values")

print("\n--- Edges ---")
edge_missing = df_edges.isnull().sum()
print(edge_missing[edge_missing > 0].to_string() if edge_missing.sum() > 0 else "   No missing values")

# ── 5. Deduplicated edge-level analysis ─────────────────────────────────────
# CSV has multiple rows per link (different peak scenarios), so create a
# deduplicated version for edge-level analysis.
df_link = df_csv.groupby("link_id").agg(
    src_node=("src_node", "first"),
    dst_node=("dst_node", "first"),
    cap=("cap", "first"),
    thp=("thp", "first"),
    util=("util", "first"),
    peak_max=("peak", "max"),
    peak_mean=("peak", "mean"),
    leaf_degree=("leaf_degree", "first"),
    predicted_util_max=("predicted_util", "max"),
    predicted_util_mean=("predicted_util", "mean"),
    headroom_min=("headroom_mbps", "min"),
    n_records=("peak", "count"),
).reset_index()

print(f"\n--- Deduplicated link-level summary ---")
print(f"   Unique links: {len(df_link)}")
print(f"   Records per link: min={df_link['n_records'].min()}, "
      f"max={df_link['n_records'].max()}, "
      f"mean={df_link['n_records'].mean():.1f}")


# =============================================================================
# VISUALIZATIONS
# =============================================================================

# ── FIGURE 1: Overview Dashboard ────────────────────────────────────────────
print("\n" + "─" * 70)
print("  Generating Figure 1: Overview Dashboard...")
print("─" * 70)

fig = plt.figure(figsize=(20, 14))
fig.suptitle("IOH-TX Network — EDA Overview Dashboard",
             fontsize=18, fontweight="bold", y=0.98)

gs = gridspec.GridSpec(3, 3, hspace=0.4, wspace=0.35)

# 1a) Utilization Distribution (Edges)
ax1 = fig.add_subplot(gs[0, 0])
util_data = df_edges["utilization"].dropna()
ax1.hist(util_data, bins=30, color=COLORS["blue"], edgecolor="white", alpha=0.85)
ax1.axvline(util_data.mean(), color=COLORS["red"], linestyle="--", linewidth=2,
            label=f"Mean: {util_data.mean():.1f}%")
ax1.axvline(util_data.median(), color=COLORS["orange"], linestyle="--", linewidth=2,
            label=f"Median: {util_data.median():.1f}%")
ax1.set_title("Link Utilization Distribution", fontweight="bold")
ax1.set_xlabel("Utilization (%)")
ax1.set_ylabel("Count")
ax1.legend(fontsize=9)

# 1b) Capacity Distribution
ax2 = fig.add_subplot(gs[0, 1])
cap_data = df_edges["capacity"].dropna()
ax2.hist(cap_data, bins=30, color=COLORS["green"], edgecolor="white", alpha=0.85)
ax2.axvline(cap_data.mean(), color=COLORS["red"], linestyle="--", linewidth=2,
            label=f"Mean: {cap_data.mean():.0f} Mbps")
ax2.set_title("Link Capacity Distribution", fontweight="bold")
ax2.set_xlabel("Capacity (Mbps)")
ax2.set_ylabel("Count")
ax2.legend(fontsize=9)

# 1c) Throughput Distribution
ax3 = fig.add_subplot(gs[0, 2])
thp_data = df_edges["throughput"].dropna()
ax3.hist(thp_data[thp_data > 0], bins=30, color=COLORS["purple"], edgecolor="white", alpha=0.85)
ax3.axvline(thp_data[thp_data > 0].mean(), color=COLORS["red"], linestyle="--", linewidth=2,
            label=f"Mean: {thp_data[thp_data > 0].mean():.1f} Mbps")
ax3.set_title("Throughput Distribution (>0)", fontweight="bold")
ax3.set_xlabel("Throughput (Mbps)")
ax3.set_ylabel("Count")
ax3.legend(fontsize=9)

# 1d) Utilization by Category (Cacti-style buckets)
ax4 = fig.add_subplot(gs[1, 0])
bins_util = [0, 1, 25, 50, 75, 90, 100.01]
labels_util = ["0% (No Data)", "1-25%\n(Normal)", "25-50%\n(Moderate)",
               "50-75%\n(Warning)", "75-90%\n(High)", "90%+\n(Critical)"]
colors_util = [COLORS["gray"], COLORS["green"], COLORS["blue"],
               COLORS["yellow"], COLORS["orange"], COLORS["red"]]
util_cats = pd.cut(df_edges["utilization"], bins=bins_util, labels=labels_util, right=False)
util_counts = util_cats.value_counts().reindex(labels_util).fillna(0)
bars = ax4.bar(range(len(util_counts)), util_counts.values, color=colors_util, edgecolor="white")
ax4.set_xticks(range(len(util_counts)))
ax4.set_xticklabels(labels_util, fontsize=8)
ax4.set_title("Link Utilization Categories (Cacti-style)", fontweight="bold")
ax4.set_ylabel("Number of Links")
for bar, val in zip(bars, util_counts.values):
    if val > 0:
        ax4.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                 f"{int(val)}", ha="center", fontsize=9, fontweight="bold")

# 1e) Node Degree Distribution
ax5 = fig.add_subplot(gs[1, 1])
degree_data = df_nodes["connections"]
ax5.hist(degree_data, bins=range(0, degree_data.max() + 2), color=COLORS["dark"],
         edgecolor="white", alpha=0.85)
ax5.axvline(degree_data.mean(), color=COLORS["red"], linestyle="--", linewidth=2,
            label=f"Mean: {degree_data.mean():.1f}")
ax5.set_title("Node Degree Distribution", fontweight="bold")
ax5.set_xlabel("Number of Connections")
ax5.set_ylabel("Count")
ax5.legend(fontsize=9)

# 1f) Vendor Distribution (Edges)
ax6 = fig.add_subplot(gs[1, 2])
vendor_counts = df_edges["vendor"].value_counts()
wedges, texts, autotexts = ax6.pie(
    vendor_counts.values, labels=vendor_counts.index, autopct="%1.1f%%",
    colors=[COLORS["blue"], COLORS["orange"], COLORS["green"],
            COLORS["purple"], COLORS["gray"]][:len(vendor_counts)],
    startangle=140, textprops={"fontsize": 10}
)
ax6.set_title("Link Vendor Distribution", fontweight="bold")

# 1g) Link Category Distribution
ax7 = fig.add_subplot(gs[2, 0])
cat_counts = df_edges["link_category"].value_counts()
bars7 = ax7.barh(cat_counts.index, cat_counts.values,
                 color=[COLORS["blue"], COLORS["orange"]][:len(cat_counts)])
ax7.set_title("Link Category Distribution", fontweight="bold")
ax7.set_xlabel("Number of Links")
for bar, val in zip(bars7, cat_counts.values):
    ax7.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
             f"{val}", va="center", fontsize=10, fontweight="bold")

# 1h) Kabupaten Distribution (Top 10)
ax8 = fig.add_subplot(gs[2, 1])
kab_counts = df_edges["kabupaten"].value_counts().head(10)
bars8 = ax8.barh(kab_counts.index[::-1], kab_counts.values[::-1],
                 color=sns.color_palette("viridis", len(kab_counts)))
ax8.set_title("Top 10 Kabupaten by Link Count", fontweight="bold")
ax8.set_xlabel("Number of Links")
for bar, val in zip(bars8, kab_counts.values[::-1]):
    ax8.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
             f"{val}", va="center", fontsize=9, fontweight="bold")

# 1i) Category Trend Distribution
ax9 = fig.add_subplot(gs[2, 2])
trend_counts = df_edges["category_trend"].value_counts()
trend_colors = {"Low": COLORS["green"], "Medium": COLORS["yellow"],
                "High": COLORS["orange"], "Critical": COLORS["red"]}
bars9 = ax9.bar(trend_counts.index,
                trend_counts.values,
                color=[trend_colors.get(t, COLORS["gray"]) for t in trend_counts.index],
                edgecolor="white")
ax9.set_title("Category Trend Distribution", fontweight="bold")
ax9.set_ylabel("Number of Links")
for bar, val in zip(bars9, trend_counts.values):
    ax9.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
             f"{val}", ha="center", fontsize=10, fontweight="bold")

fig.savefig(OUTPUT_DIR / "01_overview_dashboard.png")
plt.close(fig)
print("   Saved: eda_output/01_overview_dashboard.png")


# ── FIGURE 2: Correlation & Scatter Analysis ────────────────────────────────
print("  Generating Figure 2: Correlation & Scatter...")

fig2, axes2 = plt.subplots(2, 2, figsize=(16, 14))
fig2.suptitle("IOH-TX Network — Correlation & Relationship Analysis",
              fontsize=16, fontweight="bold")

# 2a) Correlation Heatmap (CSV data)
ax = axes2[0, 0]
corr_cols = ["cap", "thp", "util", "peak", "leaf_degree", "predicted_util", "headroom_mbps"]
corr_labels = ["Capacity", "Throughput", "Utilization", "Peak Load",
               "Leaf Degree", "Pred. Util.", "Headroom"]
corr_matrix = df_csv[corr_cols].corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
            center=0, vmin=-1, vmax=1, ax=ax, square=True,
            xticklabels=corr_labels, yticklabels=corr_labels,
            cbar_kws={"shrink": 0.8})
ax.set_title("Correlation Matrix", fontweight="bold", fontsize=12)
ax.tick_params(axis="x", rotation=45)
ax.tick_params(axis="y", rotation=0)

# 2b) Capacity vs Utilization
ax = axes2[0, 1]
scatter = ax.scatter(df_edges["capacity"], df_edges["utilization"],
                     c=df_edges["throughput"], cmap="YlOrRd",
                     alpha=0.7, s=50, edgecolors="gray", linewidths=0.5)
ax.set_xlabel("Capacity (Mbps)")
ax.set_ylabel("Utilization (%)")
ax.set_title("Capacity vs Utilization\n(color = throughput)", fontweight="bold")
plt.colorbar(scatter, ax=ax, label="Throughput (Mbps)", shrink=0.8)
ax.axhline(75, color=COLORS["orange"], linestyle="--", alpha=0.7, label="Warning (75%)")
ax.axhline(90, color=COLORS["red"], linestyle="--", alpha=0.7, label="Critical (90%)")
ax.legend(fontsize=8)

# 2c) Leaf Degree vs Predicted Utilization (link-level)
ax = axes2[1, 0]
scatter2 = ax.scatter(df_link["leaf_degree"], df_link["predicted_util_max"],
                      c=df_link["cap"], cmap="coolwarm", alpha=0.7, s=40,
                      edgecolors="gray", linewidths=0.5)
ax.set_xlabel("Leaf Degree (Hub Size)")
ax.set_ylabel("Max Predicted Utilization (%)")
ax.set_title("Hub Size vs Predicted Congestion\n(color = capacity)", fontweight="bold")
plt.colorbar(scatter2, ax=ax, label="Capacity (Mbps)", shrink=0.8)
ax.axhline(100, color=COLORS["red"], linestyle="--", alpha=0.7, label="Over-capacity (100%)")
ax.legend(fontsize=8)

# 2d) Headroom Distribution
ax = axes2[1, 1]
headroom = df_link["headroom_min"]
colors_hr = [COLORS["red"] if h < 0 else COLORS["green"] for h in headroom]
ax.hist(headroom, bins=40, color=COLORS["blue"], edgecolor="white", alpha=0.85)
ax.axvline(0, color=COLORS["red"], linestyle="-", linewidth=2, label="Zero Headroom")
ax.axvline(headroom.mean(), color=COLORS["orange"], linestyle="--", linewidth=2,
           label=f"Mean: {headroom.mean():.0f} Mbps")
n_negative = (headroom < 0).sum()
n_positive = (headroom >= 0).sum()
ax.set_title(f"Link Headroom Distribution\n(Over-subscribed: {n_negative}, "
             f"OK: {n_positive})", fontweight="bold")
ax.set_xlabel("Headroom (Mbps)")
ax.set_ylabel("Count")
ax.legend(fontsize=9)

fig2.tight_layout()
fig2.savefig(OUTPUT_DIR / "02_correlation_scatter.png")
plt.close(fig2)
print("   Saved: eda_output/02_correlation_scatter.png")


# ── FIGURE 3: Per-Kabupaten Analysis ────────────────────────────────────────
print("  Generating Figure 3: Per-Kabupaten Analysis...")

fig3, axes3 = plt.subplots(2, 2, figsize=(18, 14))
fig3.suptitle("IOH-TX Network — Per-Kabupaten Analysis",
              fontsize=16, fontweight="bold")

# 3a) Average Utilization by Kabupaten
ax = axes3[0, 0]
kab_util = df_edges.groupby("kabupaten")["utilization"].mean().sort_values(ascending=True)
colors_kab = [COLORS["red"] if u > 75 else COLORS["orange"] if u > 50
              else COLORS["yellow"] if u > 25 else COLORS["green"] for u in kab_util]
ax.barh(kab_util.index, kab_util.values, color=colors_kab, edgecolor="white")
ax.set_title("Average Utilization by Kabupaten", fontweight="bold")
ax.set_xlabel("Average Utilization (%)")
ax.axvline(75, color=COLORS["red"], linestyle="--", alpha=0.5, label="Warning")
ax.legend(fontsize=8)

# 3b) Average Capacity by Kabupaten
ax = axes3[0, 1]
kab_cap = df_edges.groupby("kabupaten")["capacity"].mean().sort_values(ascending=True)
ax.barh(kab_cap.index, kab_cap.values, color=COLORS["blue"], edgecolor="white", alpha=0.85)
ax.set_title("Average Capacity by Kabupaten", fontweight="bold")
ax.set_xlabel("Average Capacity (Mbps)")

# 3c) Box plot: Utilization per Kabupaten
ax = axes3[1, 0]
kab_order = df_edges.groupby("kabupaten")["utilization"].median().sort_values(ascending=False).index
df_edges_plot = df_edges[df_edges["kabupaten"].isin(kab_order)]
sns.boxplot(data=df_edges_plot, x="utilization", y="kabupaten", order=kab_order,
            palette="YlOrRd", ax=ax)
ax.set_title("Utilization Distribution per Kabupaten", fontweight="bold")
ax.set_xlabel("Utilization (%)")
ax.axvline(75, color=COLORS["red"], linestyle="--", alpha=0.5)

# 3d) Kabupaten summary heatmap
ax = axes3[1, 1]
kab_summary = df_edges.groupby("kabupaten").agg(
    n_links=("link_id", "count"),
    avg_util=("utilization", "mean"),
    avg_cap=("capacity", "mean"),
    avg_thp=("throughput", "mean"),
).round(1)
kab_summary_norm = kab_summary.apply(lambda x: (x - x.min()) / (x.max() - x.min() + 1e-9))
sns.heatmap(kab_summary_norm.T, annot=kab_summary.T.values, fmt=".1f",
            cmap="YlOrRd", ax=ax, cbar_kws={"shrink": 0.8})
ax.set_title("Kabupaten Summary Heatmap\n(values = actual, color = normalized)", fontweight="bold")
ax.tick_params(axis="x", rotation=45)

fig3.tight_layout()
fig3.savefig(OUTPUT_DIR / "03_kabupaten_analysis.png")
plt.close(fig3)
print("   Saved: eda_output/03_kabupaten_analysis.png")


# ── FIGURE 4: Vendor & Link Category Analysis ──────────────────────────────
print("  Generating Figure 4: Vendor & Category Analysis...")

fig4, axes4 = plt.subplots(2, 2, figsize=(16, 12))
fig4.suptitle("IOH-TX Network — Vendor & Link Category Analysis",
              fontsize=16, fontweight="bold")

# 4a) Utilization by Vendor
ax = axes4[0, 0]
sns.boxplot(data=df_edges, x="vendor", y="utilization", palette="Set2", ax=ax)
ax.set_title("Utilization by Vendor", fontweight="bold")
ax.axhline(75, color=COLORS["red"], linestyle="--", alpha=0.5)

# 4b) Capacity by Vendor
ax = axes4[0, 1]
sns.boxplot(data=df_edges, x="vendor", y="capacity", palette="Set2", ax=ax)
ax.set_title("Capacity by Vendor", fontweight="bold")

# 4c) Utilization by Link Category
ax = axes4[1, 0]
sns.violinplot(data=df_edges, x="link_category", y="utilization",
               palette="Set1", inner="box", ax=ax)
ax.set_title("Utilization by Link Category", fontweight="bold")
ax.axhline(75, color=COLORS["red"], linestyle="--", alpha=0.5)

# 4d) Category Trend vs Utilization
ax = axes4[1, 1]
trend_order = ["Low", "Medium", "High", "Critical"]
valid_trends = [t for t in trend_order if t in df_edges["category_trend"].values]
sns.boxplot(data=df_edges, x="category_trend", y="utilization",
            order=valid_trends, palette="YlOrRd", ax=ax)
ax.set_title("Utilization by Category Trend", fontweight="bold")

fig4.tight_layout()
fig4.savefig(OUTPUT_DIR / "04_vendor_category_analysis.png")
plt.close(fig4)
print("   Saved: eda_output/04_vendor_category_analysis.png")


# ── FIGURE 5: Top Critical Links ────────────────────────────────────────────
print("  Generating Figure 5: Critical Links...")

fig5, axes5 = plt.subplots(2, 1, figsize=(18, 14))
fig5.suptitle("IOH-TX Network — Critical Link Identification",
              fontsize=16, fontweight="bold")

# 5a) Top 20 links by predicted utilization
ax = axes5[0]
top_links = df_link.nlargest(20, "predicted_util_max")
colors_top = [COLORS["red"] if u > 150 else COLORS["orange"] if u > 100
              else COLORS["yellow"] for u in top_links["predicted_util_max"]]
bars_top = ax.barh(range(len(top_links)), top_links["predicted_util_max"].values,
                   color=colors_top, edgecolor="white")
ax.set_yticks(range(len(top_links)))
ax.set_yticklabels(top_links["link_id"].values, fontsize=8)
ax.axvline(100, color=COLORS["red"], linestyle="-", linewidth=2, label="100% (Over-capacity)")
ax.axvline(85, color=COLORS["orange"], linestyle="--", linewidth=1.5, label="85% (Warning)")
ax.set_title("Top 20 Links by Max Predicted Utilization (10% Growth)",
             fontweight="bold")
ax.set_xlabel("Predicted Utilization (%)")
ax.legend(fontsize=9)
ax.invert_yaxis()

# 5b) Top 20 links by worst headroom
ax = axes5[1]
worst_headroom = df_link.nsmallest(20, "headroom_min")
colors_hr = [COLORS["red"] if h < -100 else COLORS["orange"] if h < -50
             else COLORS["yellow"] if h < 0 else COLORS["green"]
             for h in worst_headroom["headroom_min"]]
bars_hr = ax.barh(range(len(worst_headroom)), worst_headroom["headroom_min"].values,
                  color=colors_hr, edgecolor="white")
ax.set_yticks(range(len(worst_headroom)))
ax.set_yticklabels(worst_headroom["link_id"].values, fontsize=8)
ax.axvline(0, color=COLORS["red"], linestyle="-", linewidth=2, label="Zero Headroom")
ax.set_title("Top 20 Links with Worst Headroom (Most Over-subscribed)",
             fontweight="bold")
ax.set_xlabel("Headroom (Mbps) — Negative = Over-subscribed")
ax.legend(fontsize=9)
ax.invert_yaxis()

fig5.tight_layout()
fig5.savefig(OUTPUT_DIR / "05_critical_links.png")
plt.close(fig5)
print("   Saved: eda_output/05_critical_links.png")


# ── FIGURE 6: Topology & Hub Analysis ───────────────────────────────────────
print("  Generating Figure 6: Topology & Hub Analysis...")

fig6, axes6 = plt.subplots(2, 2, figsize=(16, 12))
fig6.suptitle("IOH-TX Network — Topology & Hub Node Analysis",
              fontsize=16, fontweight="bold")

# 6a) Hub classification
ax = axes6[0, 0]
df_nodes["hub_type"] = pd.cut(df_nodes["connections"],
                               bins=[-1, 1, 2, 4, 100],
                               labels=["Leaf (1)", "Branch (2)", "Hub (3-4)", "Super Hub (5+)"])
hub_counts = df_nodes["hub_type"].value_counts().reindex(
    ["Leaf (1)", "Branch (2)", "Hub (3-4)", "Super Hub (5+)"])
colors_hub = [COLORS["green"], COLORS["blue"], COLORS["orange"], COLORS["red"]]
ax.bar(hub_counts.index, hub_counts.values, color=colors_hub, edgecolor="white")
ax.set_title("Node Classification by Degree", fontweight="bold")
ax.set_ylabel("Number of Nodes")
for i, (idx, val) in enumerate(hub_counts.items()):
    ax.text(i, val + 2, f"{val}", ha="center", fontweight="bold")

# 6b) ETH data coverage
ax = axes6[0, 1]
eth_coverage = df_nodes["has_eth_data"].value_counts()
labels_eth = [f"Has ETH Data ({eth_coverage.get(True, 0)})",
              f"No ETH Data ({eth_coverage.get(False, 0)})"]
ax.pie([eth_coverage.get(True, 0), eth_coverage.get(False, 0)],
       labels=labels_eth, autopct="%1.1f%%",
       colors=[COLORS["green"], COLORS["gray"]], startangle=140)
ax.set_title("ETH Data Coverage", fontweight="bold")

# 6c) Connections vs ETH peak (nodes with data)
ax = axes6[1, 0]
nodes_with_data = df_nodes[df_nodes["has_eth_data"]].copy()
if len(nodes_with_data) > 0:
    nodes_with_data["eth_peak"] = pd.to_numeric(nodes_with_data["eth_peak"], errors="coerce")
    valid_nodes = nodes_with_data.dropna(subset=["eth_peak"])
    if len(valid_nodes) > 0:
        ax.scatter(valid_nodes["connections"], valid_nodes["eth_peak"],
                   alpha=0.6, color=COLORS["blue"], edgecolors="gray", s=50)
        ax.set_xlabel("Connections (Degree)")
        ax.set_ylabel("ETH Peak Load (Mbps)")
        ax.set_title("Node Degree vs ETH Peak Load", fontweight="bold")
    else:
        ax.text(0.5, 0.5, "No valid ETH peak data", transform=ax.transAxes,
                ha="center", va="center", fontsize=14, color=COLORS["gray"])
        ax.set_title("Node Degree vs ETH Peak Load", fontweight="bold")
else:
    ax.text(0.5, 0.5, "No ETH data available", transform=ax.transAxes,
            ha="center", va="center", fontsize=14, color=COLORS["gray"])

# 6d) Vendor distribution by Kabupaten (top 8)
ax = axes6[1, 1]
top_kab = df_edges["kabupaten"].value_counts().head(8).index
df_kab_vendor = df_edges[df_edges["kabupaten"].isin(top_kab)]
kab_vendor_ct = pd.crosstab(df_kab_vendor["kabupaten"], df_kab_vendor["vendor"])
kab_vendor_ct = kab_vendor_ct.loc[top_kab]
kab_vendor_ct.plot(kind="barh", stacked=True, ax=ax,
                   color=[COLORS["blue"], COLORS["orange"], COLORS["green"],
                          COLORS["purple"]][:len(kab_vendor_ct.columns)])
ax.set_title("Vendor Distribution by Top Kabupaten", fontweight="bold")
ax.set_xlabel("Number of Links")
ax.legend(title="Vendor", fontsize=8)

fig6.tight_layout()
fig6.savefig(OUTPUT_DIR / "06_topology_hub_analysis.png")
plt.close(fig6)
print("   Saved: eda_output/06_topology_hub_analysis.png")


# ── FIGURE 7: Growth Scenario Analysis ──────────────────────────────────────
print("  Generating Figure 7: Growth Scenario...")

fig7, axes7 = plt.subplots(1, 2, figsize=(16, 7))
fig7.suptitle("IOH-TX Network — Growth Scenario Impact Analysis",
              fontsize=16, fontweight="bold")

# 7a) Current vs Predicted Utilization
ax = axes7[0]
ax.scatter(df_link["util"], df_link["predicted_util_max"],
           alpha=0.5, color=COLORS["blue"], s=30, edgecolors="gray", linewidths=0.3)
max_val = max(df_link["util"].max(), df_link["predicted_util_max"].max()) * 1.05
ax.plot([0, max_val], [0, max_val], "k--", alpha=0.3, label="1:1 line")
ax.axhline(85, color=COLORS["orange"], linestyle="--", alpha=0.5, label="85% threshold")
ax.axhline(100, color=COLORS["red"], linestyle="--", alpha=0.5, label="100% (over-capacity)")
ax.set_xlabel("Current Utilization (%)")
ax.set_ylabel("Max Predicted Utilization (%) — 10% Growth")
ax.set_title("Current vs Predicted Utilization", fontweight="bold")
ax.legend(fontsize=8)

# 7b) How many links exceed thresholds at different growth rates
ax = axes7[1]
growth_rates = [0, 5, 10, 15, 20, 25, 30]
thresholds = [85, 90, 100]
results = {}
for thr in thresholds:
    counts = []
    for gr in growth_rates:
        pred = df_link["peak_max"] * (1 + gr / 100)
        pred_util = (pred / df_link["cap"]) * 100
        counts.append((pred_util > thr).sum())
    results[f">{thr}%"] = counts

for thr_label, counts in results.items():
    ax.plot(growth_rates, counts, marker="o", linewidth=2, label=thr_label)
ax.set_xlabel("Traffic Growth Rate (%)")
ax.set_ylabel("Number of Links Exceeding Threshold")
ax.set_title("Links Exceeding Utilization Thresholds\nat Different Growth Rates", fontweight="bold")
ax.legend(title="Threshold", fontsize=9)
ax.grid(True, alpha=0.3)

fig7.tight_layout()
fig7.savefig(OUTPUT_DIR / "07_growth_scenario.png")
plt.close(fig7)
print("   Saved: eda_output/07_growth_scenario.png")


# =============================================================================
# SUMMARY REPORT (Console)
# =============================================================================
print("\n" + "=" * 70)
print("  EDA SUMMARY REPORT")
print("=" * 70)

print(f"""
NETWORK OVERVIEW:
  Total Nodes          : {len(df_nodes):,}
  Total Links (edges)  : {len(df_edges):,}
  Unique Kabupaten     : {df_edges['kabupaten'].nunique()}
  Vendors              : {', '.join(df_edges['vendor'].unique())}

LINK UTILIZATION (from topology):
  Mean                 : {df_edges['utilization'].mean():.1f}%
  Median               : {df_edges['utilization'].median():.1f}%
  Std Dev              : {df_edges['utilization'].std():.1f}%
  Max                  : {df_edges['utilization'].max():.1f}%
  Links > 75%          : {(df_edges['utilization'] > 75).sum()} ({(df_edges['utilization'] > 75).mean()*100:.1f}%)
  Links > 90%          : {(df_edges['utilization'] > 90).sum()} ({(df_edges['utilization'] > 90).mean()*100:.1f}%)

CAPACITY:
  Mean                 : {df_edges['capacity'].mean():.0f} Mbps
  Median               : {df_edges['capacity'].median():.0f} Mbps
  Min                  : {df_edges['capacity'].min():.0f} Mbps
  Max                  : {df_edges['capacity'].max():.0f} Mbps

THROUGHPUT (non-zero):
  Mean                 : {df_edges[df_edges['throughput']>0]['throughput'].mean():.1f} Mbps
  Median               : {df_edges[df_edges['throughput']>0]['throughput'].median():.1f} Mbps
  Links with 0 thp     : {(df_edges['throughput']==0).sum()} ({(df_edges['throughput']==0).mean()*100:.1f}%)

TOPOLOGY:
  Leaf nodes (1 conn)  : {(df_nodes['connections']==1).sum()}
  Branch nodes (2)     : {(df_nodes['connections']==2).sum()}
  Hub nodes (3-4)      : {((df_nodes['connections']>=3) & (df_nodes['connections']<=4)).sum()}
  Super hubs (5+)      : {(df_nodes['connections']>=5).sum()}
  Max degree           : {df_nodes['connections'].max()}
  ETH data coverage    : {df_nodes['has_eth_data'].sum()}/{len(df_nodes)} ({df_nodes['has_eth_data'].mean()*100:.1f}%)

CONGESTION RISK (Decongestion Report):
  Links analyzed       : {len(df_link)}
  Over-subscribed      : {(df_link['headroom_min'] < 0).sum()} ({(df_link['headroom_min'] < 0).mean()*100:.1f}%)
  Predicted >100% util : {(df_link['predicted_util_max'] > 100).sum()}
  Predicted >150% util : {(df_link['predicted_util_max'] > 150).sum()}
  Worst headroom       : {df_link['headroom_min'].min():.0f} Mbps
""")

# Top 5 most critical links
print("TOP 5 MOST CRITICAL LINKS (by predicted utilization):")
print("-" * 70)
top5 = df_link.nlargest(5, "predicted_util_max")[
    ["link_id", "cap", "util", "predicted_util_max", "headroom_min", "leaf_degree"]
]
for _, row in top5.iterrows():
    print(f"  {row['link_id']:30s}  cap={row['cap']:.0f}Mbps  "
          f"util={row['util']:.1f}%  pred={row['predicted_util_max']:.1f}%  "
          f"headroom={row['headroom_min']:.0f}Mbps  degree={row['leaf_degree']}")

# Top congested kabupaten
print(f"\nTOP 5 KABUPATEN BY AVG UTILIZATION:")
print("-" * 70)
kab_avg = df_edges.groupby("kabupaten").agg(
    avg_util=("utilization", "mean"),
    max_util=("utilization", "max"),
    n_links=("link_id", "count")
).sort_values("avg_util", ascending=False).head(5)
for kab, row in kab_avg.iterrows():
    print(f"  {kab:25s}  avg={row['avg_util']:.1f}%  max={row['max_util']:.1f}%  "
          f"links={row['n_links']}")

print(f"\n{'=' * 70}")
print(f"  All visualizations saved to: {OUTPUT_DIR.resolve()}/")
print(f"  Total figures generated: 7")
print(f"{'=' * 70}")
