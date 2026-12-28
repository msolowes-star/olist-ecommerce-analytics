# E-Commerce Data Integration & Business Analytics
**Moshe Soloweszyk | SQL, Python, SQLite & Business Intelligence**

![Project cover](visualizations/olist_project_cover.png)

## Executive summary
I used nine relational datasets from the Brazilian Olist marketplace to investigate 99,441 orders recorded between 2016 and 2018. The original project uses pandas, SQLite, SQLAlchemy and SQL to integrate the data and answer nine business questions on customer behavior, revenue proxies, seller performance, delivery, payment preferences and geographic distances.

**[Open the original completed Colab notebook](https://colab.research.google.com/drive/189ZFsDsgp0JOu3xnf7RehMpzgqprZazs?usp=sharing)**

### Key findings from the original saved outputs
| Result | Business interpretation |
|---|---|
| 99,441 orders; 112,650 line items; 9 datasets | Relational data integration across multiple business functions |
| R$160.99 mean order payment; 96,095 customers with payment records | Baseline for spending and customer analysis |
| 97.02% of orders marked delivered | Delivery completion is strong overall; this is not on-time delivery |
| 4,077 out of 7,269 January 2018 orders received at least one five-star review (56.09%) | Illustrates customer satisfaction measurement; denominator includes orders without reviews |
| São Paulo city recorded R$2.20M in order payments; Rio de Janeiro city R$1.16M | Geographic prioritization opportunity |
| São Paulo state recorded R$6.00M in payments across the available period | Largest geographic market by recorded payments |
| Credit cards ranked first in 73 product categories | Checkout design should support credit-card payments well |

![Selected findings](visualizations/olist_business_findings.png)

Payment values are gross recorded order payments, not recognized marketplace revenue, and may include freight, canceled or refunded orders. Seller merchandise values use item prices, not payment totals. The first and last years have incomplete coverage, so raw year-on-year growth comparisons are misleading. Results above were read from the original notebook's saved outputs; the underlying source files were not rerun here.

## Technical workflow
1. Load and inspect nine CSV files with pandas.
2. Import the tables into SQLite through SQLAlchemy in the original notebook.
3. Use SQL joins, CTEs, window functions (LAG, ROW_NUMBER), conditional aggregation and distinct counts.
4. Visualize and explain results with Matplotlib.
5. As a proposed extension, run explicit table-grain tests, prepare BI facts, analyze repeat purchasing and late delivery, and create an interactive Power BI report.

![Logical relationships](visualizations/olist_relational_data_model.png)

The diagram shows logical source relationships, not enforced SQLite constraints. A customer's order-specific ID differs from their persistent buyer ID. Payments, items and reviews can have multiple records for an order: aggregating them separately prevents inflated totals. Raw geolocation ZIPs are nonunique; aggregate them before joins.

## Original project questions
- January 2018 five-star order share
- Customer purchase trends by year
- Customer and overall average order values
- Top five cities by recorded payments
- Recorded payments by state and year
- Seller merchandise values, order items, distinct customers and five-star order reviews
- Delivery status by state
- Leading payment method by product category
- Approximate straight-line distance between city centroids

## Recommendations
- Prioritize geographic marketing and seller support in high-volume markets, while comparing average order value and fulfillment performance.
- Investigate late delivery's association with reviews before making operational decisions; delivery status does not establish punctuality.
- Assess repeat purchasing with customer_unique_id and appropriate date coverage.
- Compare seller performance across all sellers by distinct metrics, not just a ranking restricted to the ten largest merchandise sellers.

## Reproduce or extend
The original notebook is linked above. The new reproducible extension is separate from the original and includes SQL queries, integrity tests and export code for Power BI. It was smoke-tested with small fabricated fixtures, not rerun against raw Olist files; extension results must be generated and validated before presenting them as findings.

1. Download the [Olist source dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and extract the nine CSVs to `data/raw/`. See `data/README.md`.
2. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Generate and audit the Power BI data (one row per order and one per item):
   ```bash
   python scripts/build_analytics.py --data-dir data/raw
   ```
   Alternatively, use the database created in the original notebook:
   ```bash
   python scripts/build_analytics.py --existing-db /path/to/brazilian_ecommerce.db
   ```
4. Open `notebooks/portfolio_extension.ipynb` for expanded analysis. If running in Colab, upload/extract this repository locally and adjust paths as described in the notebook.
5. Build the report using [the Power BI guide](powerbi/BUILD_GUIDE.md), [DAX measures](powerbi/measures.dax), and supplied theme.

## Repository
- `notebooks/` — original Colab link and extension notebook
- `sql/` — order and item grain exports, additional business queries
- `scripts/` — data-loading, data-quality, and export pipeline
- `data/reported_results/` — original saved aggregate results
- `visualizations/` — portfolio-ready summaries
- `powerbi/` — modeling instructions, DAX measures and theme
- `tests/` — synthetic fixture smoke test (no source order records included)

**Status:** Original SQL project complete. Portfolio assets and reproducible extension prepared. Power BI report remains to be assembled and verified using actual outputs.
