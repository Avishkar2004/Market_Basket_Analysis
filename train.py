"""
train.py - Market Basket Analysis using Association Rule Mining.

Pipeline modules:
  (a) Data Loading & Cleaning
  (b) Exploratory Data Analysis (saves 4 insight charts)
  (c) Transaction Encoding (One-Hot Boolean Matrix)
  (d) Frequent Itemset Mining & Algorithm Benchmarking (Apriori, FP-Growth, Eclat)
  (e) Association Rule Generation, Evaluation & Artifact Persistence
"""

from __future__ import annotations

import json
import os
import statistics
import time
from collections import Counter
from itertools import combinations
from typing import Dict, FrozenSet, List, Tuple

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth
from mlxtend.preprocessing import TransactionEncoder

# Cohesive publication palette matching academic report figures
BLUE = "#2b7de9"
ORANGE = "#e97132"
GREEN = "#1f9e6b"
SLATE = "#475569"

DATA_PATH = os.path.join("data", "groceries.csv")
CHARTS_DIR = "charts"
ARTIFACTS_DIR = "artifacts"

PRIMARY_MIN_SUPPORT = 0.01
PRIMARY_MIN_CONFIDENCE = 0.25
PRIMARY_MIN_LIFT = 1.0
BENCHMARK_SUPPORTS = [0.005, 0.01, 0.015, 0.02, 0.03]


def ensure_directories() -> None:
    """Create output directories for charts and model artifacts."""
    os.makedirs(CHARTS_DIR, exist_ok=True)
    os.makedirs(ARTIFACTS_DIR, exist_ok=True)


def load_and_clean_transactions(filepath: str) -> Tuple[List[List[str]], Dict[str, object]]:
    """
    Module (a): Load raw transaction lines, strip whitespace, drop blanks,
    and deduplicate items within each basket.
    """
    raw_transactions: List[List[str]] = []
    with open(filepath, "r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped:
                continue
            items = [item.strip() for item in stripped.split(",") if item.strip()]
            if items:
                raw_transactions.append(items)

    raw_item_entries = sum(len(t) for t in raw_transactions)
    cleaned_transactions = [list(dict.fromkeys(t)) for t in raw_transactions]
    duplicate_entries_removed = raw_item_entries - sum(len(t) for t in cleaned_transactions)

    basket_sizes = [len(t) for t in cleaned_transactions]
    item_counter = Counter(item for t in cleaned_transactions for item in t)

    summary = {
        "total_transactions": len(cleaned_transactions),
        "raw_item_entries": raw_item_entries,
        "duplicate_entries_removed": duplicate_entries_removed,
        "total_item_occurrences": sum(basket_sizes),
        "unique_items": len(item_counter),
        "min_basket_size": min(basket_sizes),
        "max_basket_size": max(basket_sizes),
        "mean_basket_size": round(statistics.mean(basket_sizes), 2),
        "median_basket_size": statistics.median(basket_sizes),
        "single_item_baskets": sum(1 for s in basket_sizes if s == 1),
        "multi_item_baskets": sum(1 for s in basket_sizes if s > 1),
        "matrix_density_pct": round(
            (sum(basket_sizes) / (len(cleaned_transactions) * len(item_counter))) * 100.0, 2
        ),
    }
    return cleaned_transactions, summary


def encode_transactions(transactions: List[List[str]]) -> pd.DataFrame:
    """Module (c): Convert variable-length transactions into a one-hot Boolean matrix."""
    encoder = TransactionEncoder()
    encoded_array = encoder.fit(transactions).transform(transactions)
    return pd.DataFrame(encoded_array, columns=encoder.columns_)


def run_eclat(transactions: List[List[str]], min_support: float) -> pd.DataFrame:
    """
    Mine frequent itemsets using the vertical TID-list intersection (Eclat) algorithm.
    Returns a DataFrame with columns ['support', 'itemsets'] compatible with mlxtend.
    """
    n_txns = len(transactions)
    min_count = min_support * n_txns

    tid_lists: Dict[str, set[int]] = {}
    for tid, basket in enumerate(transactions):
        for item in basket:
            tid_lists.setdefault(item, set()).add(tid)

    # Sort frequent 1-itemsets deterministically
    freq_items: List[Tuple[Tuple[str, ...], set[int]]] = sorted(
        [((item,), tids) for item, tids in tid_lists.items() if len(tids) >= min_count],
        key=lambda x: x[0],
    )

    results: List[Tuple[float, FrozenSet[str]]] = []

    def dfs(prefix_items: List[Tuple[Tuple[str, ...], set[int]]]) -> None:
        for i in range(len(prefix_items)):
            itemset_a, tids_a = prefix_items[i]
            results.append((len(tids_a) / n_txns, frozenset(itemset_a)))
            suffix: List[Tuple[Tuple[str, ...], set[int]]] = []
            for j in range(i + 1, len(prefix_items)):
                itemset_b, tids_b = prefix_items[j]
                inter = tids_a & tids_b
                if len(inter) >= min_count:
                    merged = itemset_a + (itemset_b[-1],)
                    suffix.append((merged, inter))
            if suffix:
                dfs(suffix)

    dfs(freq_items)
    if not results:
        return pd.DataFrame(columns=["support", "itemsets"])
    return pd.DataFrame(results, columns=["support", "itemsets"])


def configure_plot_style() -> None:
    """Set consistent clean matplotlib styling for all saved figures."""
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#334155",
            "axes.linewidth": 0.9,
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.labelsize": 10,
        }
    )


def generate_eda_charts(
    transactions: List[List[str]], basket_df: pd.DataFrame
) -> Dict[str, object]:
    """Module (b): Draw and save exploratory charts and compute EDA summaries."""
    configure_plot_style()
    n_txns = len(transactions)
    item_counts = basket_df.sum().sort_values(ascending=False)

    # Chart 1: Top 10 Most Frequently Purchased Items
    top10 = item_counts.head(10)
    fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=220)
    bars = ax.barh(top10.index[::-1], top10.values[::-1], color=BLUE, height=0.68)
    for bar, val in zip(bars, top10.values[::-1]):
        pct = (val / n_txns) * 100.0
        ax.text(
            val + 35,
            bar.get_y() + bar.get_height() / 2,
            f"{int(val):,} ({pct:.1f}%)",
            va="center",
            fontsize=8.8,
            color="#1e293b",
        )
    ax.set_xlim(0, top10.max() * 1.24)
    ax.set_title("Top 10 Most Frequently Purchased Grocery Items", fontweight="bold", pad=10)
    ax.set_xlabel("Number of Transactions")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "eda_top_items.png"), dpi=220)
    plt.close()

    # Chart 2: Basket Size Distribution
    sizes = pd.Series([len(t) for t in transactions])
    size_counts = sizes.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=220)
    display_sizes = size_counts[size_counts.index <= 15]
    tail_count = int(size_counts[size_counts.index > 15].sum())
    labels = [str(idx) for idx in display_sizes.index] + ["16+"]
    values = list(display_sizes.values) + [tail_count]
    colors = [BLUE if i < len(labels) - 1 else ORANGE for i in range(len(labels))]
    bars = ax.bar(labels, values, color=colors, width=0.72)
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 30,
            f"{int(val)}",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#1e293b",
        )
    ax.axvline(
        x=min(float(sizes.mean()) - 1.0, len(labels) - 1),
        color=ORANGE,
        linestyle="--",
        linewidth=1.5,
        label=f"Mean basket size = {sizes.mean():.2f} items",
    )
    ax.set_ylim(0, max(values) * 1.16)
    ax.set_title("Distribution of Basket Size (Items per Transaction)", fontweight="bold", pad=10)
    ax.set_xlabel("Number of Items in Basket")
    ax.set_ylabel("Number of Transactions")
    ax.legend(frameon=True, facecolor="white")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "eda_basket_size.png"), dpi=220)
    plt.close()

    # Chart 3: Top 10 Co-occurring Item Pairs
    pair_counter: Counter[Tuple[str, str]] = Counter()
    for basket in transactions:
        if len(basket) >= 2:
            for pair in combinations(sorted(basket), 2):
                pair_counter[pair] += 1
    top_pairs = pair_counter.most_common(10)
    pair_labels = [f"{a} + {b}" for (a, b), _ in top_pairs]
    pair_vals = [cnt for _, cnt in top_pairs]

    fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=220)
    bars = ax.barh(pair_labels[::-1], pair_vals[::-1], color=GREEN, height=0.66)
    for bar, val in zip(bars, pair_vals[::-1]):
        pct = (val / n_txns) * 100.0
        ax.text(
            val + 12,
            bar.get_y() + bar.get_height() / 2,
            f"{val} ({pct:.2f}%)",
            va="center",
            fontsize=8.8,
            color="#1e293b",
        )
    ax.set_xlim(0, max(pair_vals) * 1.24)
    ax.set_title("Top 10 Most Frequent Co-occurring Item Pairs", fontweight="bold", pad=10)
    ax.set_xlabel("Co-occurrence Count (Transactions)")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "eda_top_pairs.png"), dpi=220)
    plt.close()

    # Chart 4: Frequent Itemsets & Rules Sensitivity vs Minimum Support
    supp_grid = [0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.05]
    itemset_counts = []
    rule_counts = []
    for supp in supp_grid:
        fi = fpgrowth(basket_df, min_support=supp, use_colnames=True)
        rl = association_rules(fi, metric="confidence", min_threshold=PRIMARY_MIN_CONFIDENCE)
        rl = rl[rl["lift"] >= PRIMARY_MIN_LIFT]
        itemset_counts.append(len(fi))
        rule_counts.append(len(rl))

    fig, ax = plt.subplots(figsize=(8.0, 4.4), dpi=220)
    x_labels = [f"{s*100:.2f}%" for s in supp_grid]
    ax.plot(x_labels, itemset_counts, marker="o", linewidth=2.2, color=BLUE, label="Frequent Itemsets")
    ax.plot(x_labels, rule_counts, marker="s", linewidth=2.2, color=ORANGE, label="Association Rules (conf >= 25%)")
    for x, ic, rc in zip(x_labels, itemset_counts, rule_counts):
        ax.text(x, ic + 28, str(ic), ha="center", va="bottom", fontsize=8.2, color=BLUE, fontweight="bold")
        y_rc = rc - 48 if rc > 60 else rc + 16
        va_rc = "top" if rc > 60 else "bottom"
        if rc <= 20:
            y_rc = max(rc - 12, 2)
            va_rc = "top"
        ax.text(x, y_rc, str(rc), ha="center", va=va_rc, fontsize=8.2, color=ORANGE, fontweight="bold")
    ax.set_ylim(-35, max(itemset_counts) * 1.15)
    ax.set_title("Effect of Minimum Support on Itemsets and Rules Generated", fontweight="bold", pad=10)
    ax.set_xlabel("Minimum Support Threshold")
    ax.set_ylabel("Count")
    ax.legend(frameon=True, facecolor="white")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "eda_support_sensitivity.png"), dpi=220)
    plt.close()

    return {
        "top_10_items": [
            {"item": k, "count": int(v), "support_pct": round((v / n_txns) * 100.0, 2)}
            for k, v in top10.items()
        ],
        "top_10_pairs": [
            {"pair": f"{a} + {b}", "count": int(c), "support_pct": round((c / n_txns) * 100.0, 2)}
            for (a, b), c in top_pairs
        ],
        "sensitivity": [
            {
                "min_support": s,
                "frequent_itemsets": ic,
                "rules": rc,
            }
            for s, ic, rc in zip(supp_grid, itemset_counts, rule_counts)
        ],
    }


def benchmark_algorithms(
    transactions: List[List[str]], basket_df: pd.DataFrame, repeats: int = 5
) -> List[Dict[str, object]]:
    """
    Module (d): Run Apriori, FP-Growth, and Eclat across multiple support thresholds
    (1 warmup + median of `repeats` runs) and verify identical frequent itemset outputs.
    """
    # Warmup pass to eliminate one-time Python/NumPy dispatch overhead
    _ = apriori(basket_df, min_support=0.05, use_colnames=True)
    _ = fpgrowth(basket_df, min_support=0.05, use_colnames=True)
    _ = run_eclat(transactions, min_support=0.05)

    records: List[Dict[str, object]] = []

    for supp in BENCHMARK_SUPPORTS:
        ap_runs, fp_runs, ec_runs = [], [], []
        fi_ap = fi_fp = fi_ec = None

        for _ in range(repeats):
            t0 = time.perf_counter()
            fi_ap = apriori(basket_df, min_support=supp, use_colnames=True)
            ap_runs.append((time.perf_counter() - t0) * 1000.0)

            t0 = time.perf_counter()
            fi_fp = fpgrowth(basket_df, min_support=supp, use_colnames=True)
            fp_runs.append((time.perf_counter() - t0) * 1000.0)

            t0 = time.perf_counter()
            fi_ec = run_eclat(transactions, min_support=supp)
            ec_runs.append((time.perf_counter() - t0) * 1000.0)

        set_ap = set(fi_ap["itemsets"])
        set_fp = set(fi_fp["itemsets"])
        set_ec = set(fi_ec["itemsets"])
        if not (set_ap == set_fp == set_ec):
            raise AssertionError(f"Itemset mismatch at min_support={supp}")

        records.append(
            {
                "min_support": supp,
                "min_support_pct": f"{supp*100:.1f}%",
                "itemsets_count": len(fi_fp),
                "apriori_ms": round(statistics.median(ap_runs), 2),
                "fpgrowth_ms": round(statistics.median(fp_runs), 2),
                "eclat_ms": round(statistics.median(ec_runs), 2),
            }
        )
    return records


def generate_result_charts(
    benchmark_records: List[Dict[str, object]],
    rules_df: pd.DataFrame,
    basket_df: pd.DataFrame,
) -> None:
    """Module (e): Draw and save algorithm comparison, rule scatter, lift heatmap, and top rules."""
    configure_plot_style()

    # Figure 5.5: Algorithm Execution Time Comparison
    labels = [r["min_support_pct"] for r in benchmark_records]
    ap_times = [r["apriori_ms"] for r in benchmark_records]
    fp_times = [r["fpgrowth_ms"] for r in benchmark_records]
    ec_times = [r["eclat_ms"] for r in benchmark_records]

    x = np.arange(len(labels))
    width = 0.26
    fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=220)
    b1 = ax.bar(x - width, ap_times, width, label="Apriori", color=BLUE)
    b2 = ax.bar(x, fp_times, width, label="FP-Growth", color=ORANGE)
    b3 = ax.bar(x + width, ec_times, width, label="Eclat", color=GREEN)

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + max(ap_times) * 0.015,
                f"{h:.1f}",
                ha="center",
                va="bottom",
                fontsize=7.6,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, max(ap_times + ec_times + fp_times) * 1.18)
    ax.set_title("Execution Time Comparison Across Minimum Support Thresholds", fontweight="bold", pad=10)
    ax.set_xlabel("Minimum Support Threshold")
    ax.set_ylabel("Execution Time (milliseconds)")
    ax.legend(ncol=3, loc="upper right", frameon=True, facecolor="white")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "algo_comparison.png"), dpi=220)
    plt.close()

    # Figure 5.4 / Scatter: Support vs Confidence colored by Lift
    fig, ax = plt.subplots(figsize=(8.0, 4.6), dpi=220)
    scatter = ax.scatter(
        rules_df["support"] * 100.0,
        rules_df["confidence"] * 100.0,
        c=rules_df["lift"],
        cmap="viridis",
        s=45,
        alpha=0.82,
        edgecolors="#1e293b",
        linewidths=0.4,
    )
    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label("Lift")
    ax.set_title("Association Rules: Support vs Confidence (Colored by Lift)", fontweight="bold", pad=10)
    ax.set_xlabel("Support (%)")
    ax.set_ylabel("Confidence (%)")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "support_confidence_lift.png"), dpi=220)
    plt.close()

    # Figure 5.6: Pairwise Lift Heatmap for Top 8 Most Frequent Items
    top8_items = list(basket_df.sum().sort_values(ascending=False).head(8).index)
    n_txns = len(basket_df)
    lift_matrix = pd.DataFrame(1.0, index=top8_items, columns=top8_items)
    supports = basket_df[top8_items].mean()
    for i, item_a in enumerate(top8_items):
        for j, item_b in enumerate(top8_items):
            if i == j:
                lift_matrix.loc[item_a, item_b] = np.nan
            else:
                co_supp = float((basket_df[item_a] & basket_df[item_b]).sum()) / n_txns
                lift_matrix.loc[item_a, item_b] = co_supp / (supports[item_a] * supports[item_b])

    fig, ax = plt.subplots(figsize=(7.6, 5.4), dpi=220)
    sns.heatmap(
        lift_matrix,
        annot=True,
        fmt=".2f",
        cmap="Blues",
        linewidths=0.6,
        linecolor="#e2e8f0",
        cbar_kws={"label": "Pairwise Lift"},
        ax=ax,
    )
    ax.set_title("Pairwise Lift Heatmap Among Top 8 Grocery Items", fontweight="bold", pad=10)
    plt.xticks(rotation=30, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "top_items_lift_heatmap.png"), dpi=220)
    plt.close()

    # Figure 5.7: Top 10 Association Rules by Lift
    top10_rules = rules_df.sort_values(["lift", "confidence"], ascending=[False, False]).head(10).copy()
    top10_rules["rule_label"] = top10_rules.apply(
        lambda r: f"{', '.join(sorted(r['antecedents']))}  ->  {', '.join(sorted(r['consequents']))}",
        axis=1,
    )
    fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=220)
    bars = ax.barh(
        top10_rules["rule_label"].iloc[::-1],
        top10_rules["lift"].iloc[::-1],
        color=BLUE,
        height=0.66,
    )
    for bar, lift_val, conf_val in zip(
        bars, top10_rules["lift"].iloc[::-1], top10_rules["confidence"].iloc[::-1]
    ):
        ax.text(
            lift_val + 0.05,
            bar.get_y() + bar.get_height() / 2,
            f"{lift_val:.2f} (conf {conf_val*100:.1f}%)",
            va="center",
            fontsize=8.3,
            color="#1e293b",
        )
    ax.set_xlim(0, top10_rules["lift"].max() * 1.38)
    ax.set_title("Top 10 Association Rules Ranked by Lift", fontweight="bold", pad=10)
    ax.set_xlabel("Lift")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "top_rules_lift.png"), dpi=220)
    plt.close()


def format_rules_for_export(rules_df: pd.DataFrame) -> pd.DataFrame:
    """Add human-readable antecedent/consequent strings for persistence and UI display."""
    formatted = rules_df.copy()
    formatted["antecedent_list"] = formatted["antecedents"].apply(lambda s: sorted(list(s)))
    formatted["consequent_list"] = formatted["consequents"].apply(lambda s: sorted(list(s)))
    formatted["antecedent_str"] = formatted["antecedent_list"].apply(lambda x: ", ".join(x))
    formatted["consequent_str"] = formatted["consequent_list"].apply(lambda x: ", ".join(x))
    return formatted.sort_values(["lift", "confidence", "support"], ascending=[False, False, False]).reset_index(drop=True)


def main() -> None:
    ensure_directories()

    # 1. Load & Clean
    transactions, dataset_summary = load_and_clean_transactions(DATA_PATH)
    # 2. One-Hot Encode
    basket_df = encode_transactions(transactions)
    # 3. Exploratory Data Analysis Charts
    eda_summary = generate_eda_charts(transactions, basket_df)
    # 4. Benchmark Apriori vs FP-Growth vs Eclat
    benchmark_records = benchmark_algorithms(transactions, basket_df)

    # 5. Select Fastest Algorithm at Primary Threshold (Eclat) and Mine Primary Rules
    t0 = time.perf_counter()
    frequent_itemsets = run_eclat(transactions, min_support=PRIMARY_MIN_SUPPORT)
    mining_time_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    frequent_itemsets["length"] = frequent_itemsets["itemsets"].apply(len)

    raw_rules = association_rules(
        frequent_itemsets, metric="confidence", min_threshold=PRIMARY_MIN_CONFIDENCE
    )
    filtered_rules = raw_rules[raw_rules["lift"] >= PRIMARY_MIN_LIFT].copy()
    rules_df = format_rules_for_export(filtered_rules)

    # 6. Result Charts
    generate_result_charts(benchmark_records, rules_df, basket_df)

    # 7. Save Artifacts
    item_frequencies = (basket_df.sum() / len(basket_df)).sort_values(ascending=False).to_dict()
    model_bundle = {
        "selected_algorithm": "Eclat",
        "min_support": PRIMARY_MIN_SUPPORT,
        "min_confidence": PRIMARY_MIN_CONFIDENCE,
        "min_lift": PRIMARY_MIN_LIFT,
        "frequent_itemsets": frequent_itemsets,
        "rules": rules_df,
        "items": sorted(list(basket_df.columns)),
        "item_frequencies": item_frequencies,
        "dataset_summary": dataset_summary,
    }
    joblib.dump(model_bundle, os.path.join(ARTIFACTS_DIR, "association_rules.pkl"))

    itemset_length_dist = frequent_itemsets["length"].value_counts().sort_index().to_dict()
    top_rules_records = [
        {
            "antecedents": row["antecedent_str"],
            "consequents": row["consequent_str"],
            "support": round(float(row["support"]), 4),
            "confidence": round(float(row["confidence"]), 4),
            "lift": round(float(row["lift"]), 4),
            "leverage": round(float(row["leverage"]), 4),
            "conviction": round(float(row["conviction"]), 4) if np.isfinite(row["conviction"]) else None,
        }
        for _, row in rules_df.head(20).iterrows()
    ]

    metrics_payload = {
        "selected_algorithm": "Eclat",
        "primary_thresholds": {
            "min_support": PRIMARY_MIN_SUPPORT,
            "min_confidence": PRIMARY_MIN_CONFIDENCE,
            "min_lift": PRIMARY_MIN_LIFT,
        },
        "dataset_summary": dataset_summary,
        "eda_summary": eda_summary,
        "primary_mining_summary": {
            "frequent_itemsets_total": int(len(frequent_itemsets)),
            "itemset_length_distribution": {str(k): int(v) for k, v in itemset_length_dist.items()},
            "rules_generated": int(len(rules_df)),
            "mining_time_ms": mining_time_ms,
            "max_lift": round(float(rules_df["lift"].max()), 4),
            "mean_lift": round(float(rules_df["lift"].mean()), 4),
            "max_confidence": round(float(rules_df["confidence"].max()), 4),
            "mean_confidence": round(float(rules_df["confidence"].mean()), 4),
        },
        "algorithm_benchmark": benchmark_records,
        "top_20_rules": top_rules_records,
    }

    with open(os.path.join(ARTIFACTS_DIR, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)

    print("Training & rule mining completed successfully.")
    print(f"Transactions: {dataset_summary['total_transactions']}, Unique items: {dataset_summary['unique_items']}")
    print(f"Frequent itemsets: {len(frequent_itemsets)}, Strong rules: {len(rules_df)}")
    print("Artifacts saved to artifacts/ and charts saved to charts/.")


if __name__ == "__main__":
    main()
