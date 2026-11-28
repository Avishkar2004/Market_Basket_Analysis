# Market Basket Analysis using Association Rule Mining

An end-to-end data mining and cross-sell product recommendation system built with Python, `mlxtend`, and Streamlit on the public **Groceries** retail transaction dataset (9,835 transactions, 169 unique items).

## Project Structure

- `data/groceries.csv` — Public Groceries transaction dataset (9,835 point-of-sale baskets).
- `train.py` — Loads and cleans transactions, generates EDA charts, benchmarks **Apriori**, **FP-Growth**, and **Eclat** across multiple support thresholds, extracts strong association rules, and saves `artifacts/association_rules.pkl` and `artifacts/metrics.json`.
- `analysis.py` — Prints reproducible dataset statistics, algorithm benchmarks, top association rules, and sample basket recommendations.
- `app.py` — Interactive Streamlit web application with **Recommend**, **Data Insights**, and **Rule Explorer & Performance** tabs.
- `Market_Basket_Analysis_Report.pdf` — Complete academic project report covering Introduction, Literature Review, Methodology, System Design (Architecture, Flowchart, DFD Level 1 & 2, Use Case, Chen ER & Table ER, Pseudocode), Results & Discussion, Conclusion & Future Scope, and References.

## Setup & Usage

```powershell
# 1. Activate virtual environment (or install requirements)
.\.venv\Scripts\Activate.ps1

# 2. Run rule mining & benchmark pipeline
python train.py

# 3. Print reproducible summary statistics
python analysis.py

# 4. Launch the interactive web application
streamlit run app.py
```
