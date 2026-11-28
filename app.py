"""
app.py - Interactive Streamlit Web Application for Market Basket Analysis.

Tabs:
  1. Recommend: Interactive basket builder & cross-sell recommendation engine
  2. Data Insights: Exploratory transaction charts and dataset overview
  3. Rule Explorer & Performance: Algorithm benchmark (Apriori, FP-Growth, Eclat) & rule explorer
"""

from __future__ import annotations

import json
import os
from typing import List

import joblib
import pandas as pd
import streamlit as st

ARTIFACTS_DIR = "artifacts"
CHARTS_DIR = "charts"
BUNDLE_PATH = os.path.join(ARTIFACTS_DIR, "association_rules.pkl")
METRICS_PATH = os.path.join(ARTIFACTS_DIR, "metrics.json")

st.set_page_config(
    page_title="Market Basket Analysis",
    page_icon="🛒",
    layout="wide",
)


@st.cache_resource
def load_artifacts():
    """Load pre-mined association rules bundle and benchmark metrics."""
    if not os.path.exists(BUNDLE_PATH) or not os.path.exists(METRICS_PATH):
        return None, None
    bundle = joblib.load(BUNDLE_PATH)
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)
    return bundle, metrics


def get_recommendations(
    selected_items: List[str],
    rules_df: pd.DataFrame,
    min_confidence: float,
    min_lift: float,
) -> pd.DataFrame:
    """Match rules whose antecedent is a subset of selected_items and consequent is not in basket."""
    basket_set = set(selected_items)
    if not basket_set:
        return pd.DataFrame()

    matched = rules_df[
        rules_df["antecedents"].apply(lambda ant: ant.issubset(basket_set))
        & rules_df["consequents"].apply(lambda con: con.isdisjoint(basket_set))
        & (rules_df["confidence"] >= min_confidence)
        & (rules_df["lift"] >= min_lift)
    ].copy()

    if matched.empty:
        return matched

    matched = matched.sort_values(
        ["lift", "confidence", "support"], ascending=[False, False, False]
    ).reset_index(drop=True)
    return matched


def main() -> None:
    st.title("Market Basket Analysis & Product Recommendation")
    st.caption(
        "Discovers frequent item associations and cross-sell product recommendations "
        "using Association Rule Mining (Apriori, FP-Growth & Eclat)."
    )

    bundle, metrics = load_artifacts()
    if bundle is None or metrics is None:
        st.error(
            "Mined rule artifacts were not found. Please run `python train.py` first "
            "to generate `artifacts/association_rules.pkl` and `artifacts/metrics.json`."
        )
        st.stop()

    rules_df: pd.DataFrame = bundle["rules"]
    all_items: List[str] = bundle["items"]
    dataset_summary = metrics["dataset_summary"]
    mining_summary = metrics["primary_mining_summary"]

    tab_recommend, tab_insights, tab_performance = st.tabs(
        ["Recommend", "Data Insights", "Rule Explorer & Performance"]
    )

    # ------------------------------------------------------------------
    # TAB 1: RECOMMEND
    # ------------------------------------------------------------------
    with tab_recommend:
        col_left, col_right = st.columns([1.2, 1.3], gap="large")

        with col_left:
            st.subheader("Customer Basket")
            selected_items = st.multiselect(
                "Select items currently in the basket",
                options=all_items,
                default=["citrus fruit", "other vegetables"],
                help="Choose one or more grocery items to simulate a customer's shopping basket.",
            )

            col_s1, col_s2 = st.columns(2)
            with col_s1:
                min_conf_pct = st.slider(
                    "Minimum confidence (%)",
                    min_value=25,
                    max_value=70,
                    value=25,
                    step=5,
                )
            with col_s2:
                min_lift_val = st.slider(
                    "Minimum lift",
                    min_value=1.0,
                    max_value=3.5,
                    value=1.2,
                    step=0.1,
                )

            run_btn = st.button("Recommend items", type="primary")

        with col_right:
            st.subheader("Cross-Sell Recommendations")
            if selected_items or run_btn:
                recs = get_recommendations(
                    selected_items,
                    rules_df,
                    min_confidence=min_conf_pct / 100.0,
                    min_lift=min_lift_val,
                )
                if recs.empty:
                    st.info(
                        "No matching association rules meet the selected basket and threshold filters. "
                        "Try lowering the minimum lift/confidence or adding staple items such as "
                        "`whole milk`, `other vegetables`, `yogurt`, or `beef`."
                    )
                else:
                    top_row = recs.iloc[0]
                    st.metric(
                        label="Top Recommended Item(s)",
                        value=top_row["consequent_str"],
                        delta=f"Lift {top_row['lift']:.2f}x | Confidence {top_row['confidence']*100:.1f}%",
                    )
                    st.progress(min(float(top_row["confidence"]), 1.0))
                    st.success(
                        f"Customers buying **{top_row['antecedent_str']}** also purchase "
                        f"**{top_row['consequent_str']}** in **{top_row['confidence']*100:.1f}%** "
                        f"of transactions (Lift: **{top_row['lift']:.2f}**)."
                    )

                    display_recs = recs[
                        ["antecedent_str", "consequent_str", "support", "confidence", "lift"]
                    ].copy()
                    display_recs.columns = [
                        "Basket Trigger",
                        "Recommended",
                        "Support",
                        "Confidence",
                        "Lift",
                    ]
                    display_recs["Support"] = (display_recs["Support"] * 100).map("{:.2f}%".format)
                    display_recs["Confidence"] = (display_recs["Confidence"] * 100).map("{:.1f}%".format)
                    display_recs["Lift"] = display_recs["Lift"].map("{:.2f}".format)
                    st.dataframe(display_recs.head(8), use_container_width=True, hide_index=True)
            else:
                st.info("Select at least one item in the basket to generate product recommendations.")

    # ------------------------------------------------------------------
    # TAB 2: DATA INSIGHTS
    # ------------------------------------------------------------------
    with tab_insights:
        st.subheader("Dataset Overview")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Transactions", f"{dataset_summary['total_transactions']:,}")
        m2.metric("Unique Items", f"{dataset_summary['unique_items']}")
        m3.metric("Total Item Purchases", f"{dataset_summary['total_item_occurrences']:,}")
        m4.metric("Mean Basket Size", f"{dataset_summary['mean_basket_size']} items")

        c1, c2 = st.columns(2)
        with c1:
            st.image(
                os.path.join(CHARTS_DIR, "eda_top_items.png"),
                caption="Top 10 Most Frequently Purchased Grocery Items",
                use_container_width=True,
            )
            st.image(
                os.path.join(CHARTS_DIR, "eda_top_pairs.png"),
                caption="Top 10 Co-occurring Item Pairs",
                use_container_width=True,
            )
        with c2:
            st.image(
                os.path.join(CHARTS_DIR, "eda_basket_size.png"),
                caption="Basket Size Distribution",
                use_container_width=True,
            )
            st.image(
                os.path.join(CHARTS_DIR, "eda_support_sensitivity.png"),
                caption="Frequent Itemsets & Rules vs Minimum Support",
                use_container_width=True,
            )

    # ------------------------------------------------------------------
    # TAB 3: RULE EXPLORER & PERFORMANCE
    # ------------------------------------------------------------------
    with tab_performance:
        st.subheader("Algorithm Execution Time Benchmark (Milliseconds)")
        bench_df = pd.DataFrame(metrics["algorithm_benchmark"])
        bench_display = bench_df[
            ["min_support_pct", "itemsets_count", "apriori_ms", "fpgrowth_ms", "eclat_ms"]
        ].copy()
        bench_display.columns = [
            "Min Support",
            "Frequent Itemsets",
            "Apriori (ms)",
            "FP-Growth (ms)",
            "Eclat (ms)",
        ]
        st.dataframe(bench_display, use_container_width=True, hide_index=True)

        st.info(
            f"Selected algorithm: **{metrics['selected_algorithm']}** — discovered "
            f"**{mining_summary['frequent_itemsets_total']}** frequent itemsets and "
            f"**{mining_summary['rules_generated']}** association rules at "
            f"min_support = {metrics['primary_thresholds']['min_support']*100:.1f}%, "
            f"min_confidence = {metrics['primary_thresholds']['min_confidence']*100:.0f}%."
        )

        p1, p2 = st.columns(2)
        with p1:
            st.image(
                os.path.join(CHARTS_DIR, "algo_comparison.png"),
                caption="Execution Time Comparison: Apriori vs FP-Growth vs Eclat",
                use_container_width=True,
            )
            st.image(
                os.path.join(CHARTS_DIR, "top_items_lift_heatmap.png"),
                caption="Pairwise Lift Heatmap Among Top 8 Items",
                use_container_width=True,
            )
        with p2:
            st.image(
                os.path.join(CHARTS_DIR, "support_confidence_lift.png"),
                caption="Support vs Confidence Colored by Lift",
                use_container_width=True,
            )
            st.image(
                os.path.join(CHARTS_DIR, "top_rules_lift.png"),
                caption="Top 10 Association Rules Ranked by Lift",
                use_container_width=True,
            )

        st.subheader("Mined Association Rules Explorer")
        search_term = st.text_input("Filter rules by item name", placeholder="e.g., yogurt, root vegetables, whole milk")
        filtered = rules_df.copy()
        if search_term.strip():
            q = search_term.strip().lower()
            filtered = filtered[
                filtered["antecedent_str"].str.lower().str.contains(q)
                | filtered["consequent_str"].str.lower().str.contains(q)
            ]

        explorer_df = filtered[
            ["antecedent_str", "consequent_str", "support", "confidence", "lift", "leverage"]
        ].copy()
        explorer_df.columns = ["Antecedents", "Consequents", "Support", "Confidence", "Lift", "Leverage"]
        explorer_df["Support"] = explorer_df["Support"].map("{:.4f}".format)
        explorer_df["Confidence"] = explorer_df["Confidence"].map("{:.4f}".format)
        explorer_df["Lift"] = explorer_df["Lift"].map("{:.4f}".format)
        explorer_df["Leverage"] = explorer_df["Leverage"].map("{:.4f}".format)
        st.dataframe(explorer_df, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
