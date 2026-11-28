"""
analysis.py - Reproducibility script printing all summary statistics,
algorithm benchmarks, top association rules, and test basket recommendations
reported in the Market Basket Analysis report.
"""

from __future__ import annotations

import json
import os
from typing import List

import joblib
import pandas as pd

ARTIFACTS_DIR = "artifacts"


def recommend_for_basket(
    basket_items: List[str],
    rules_df: pd.DataFrame,
    min_conf: float = 0.25,
    min_lift: float = 1.0,
    top_k: int = 5,
) -> pd.DataFrame:
    """Return ranked consequent recommendations whose antecedents are a subset of basket_items."""
    basket_set = set(basket_items)
    if not basket_set:
        return pd.DataFrame()

    matched = rules_df[
        rules_df["antecedents"].apply(lambda ant: ant.issubset(basket_set))
        & rules_df["consequents"].apply(lambda con: con.isdisjoint(basket_set))
        & (rules_df["confidence"] >= min_conf)
        & (rules_df["lift"] >= min_lift)
    ].copy()

    if matched.empty:
        return matched

    matched = matched.sort_values(["lift", "confidence", "support"], ascending=[False, False, False])
    return matched.head(top_k)


def main() -> None:
    metrics_path = os.path.join(ARTIFACTS_DIR, "metrics.json")
    bundle_path = os.path.join(ARTIFACTS_DIR, "association_rules.pkl")

    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)
    bundle = joblib.load(bundle_path)
    rules_df = bundle["rules"]

    print("=== DATASET SUMMARY ===")
    for k, v in metrics["dataset_summary"].items():
        print(f"  {k}: {v}")

    print("\n=== TOP 10 ITEMS ===")
    for item in metrics["eda_summary"]["top_10_items"]:
        print(f"  {item['item']}: {item['count']} ({item['support_pct']}%)")

    print("\n=== TOP 10 CO-OCCURRING PAIRS ===")
    for pair in metrics["eda_summary"]["top_10_pairs"]:
        print(f"  {pair['pair']}: {pair['count']} ({pair['support_pct']}%)")

    print("\n=== PRIMARY MINING SUMMARY (min_support=0.01, min_conf=0.25) ===")
    for k, v in metrics["primary_mining_summary"].items():
        print(f"  {k}: {v}")

    print("\n=== ALGORITHM EXECUTION TIME BENCHMARK (ms) ===")
    bench_df = pd.DataFrame(metrics["algorithm_benchmark"])
    print(bench_df.to_string(index=False))

    print("\n=== TOP 10 ASSOCIATION RULES BY LIFT ===")
    top10 = rules_df.head(10)[["antecedent_str", "consequent_str", "support", "confidence", "lift", "leverage", "conviction"]]
    print(top10.to_string(index=False))

    print("\n=== TOP 10 ASSOCIATION RULES BY CONFIDENCE ===")
    top_conf = rules_df.sort_values(["confidence", "lift"], ascending=[False, False]).head(10)[
        ["antecedent_str", "consequent_str", "support", "confidence", "lift"]
    ]
    print(top_conf.to_string(index=False))

    print("\n=== SAMPLE BASKET SCENARIOS ===")
    scenarios = [
        ["citrus fruit", "other vegetables"],
        ["beef"],
        ["other vegetables", "yogurt"],
        ["rolls/buns", "sausage"],
    ]
    for idx, basket in enumerate(scenarios, start=1):
        recs = recommend_for_basket(basket, rules_df, top_k=3)
        print(f"\nScenario {idx}: Basket = {basket}")
        if recs.empty:
            print("  No matching rules.")
        else:
            for _, row in recs.iterrows():
                print(
                    f"  Recommend: {row['consequent_str']} | "
                    f"Conf={row['confidence']*100:.1f}% | Lift={row['lift']:.2f} | Supp={row['support']*100:.2f}%"
                )


if __name__ == "__main__":
    main()
