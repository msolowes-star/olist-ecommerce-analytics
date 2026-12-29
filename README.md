# Olist E-Commerce Analytics | SQL, Python & Power BI

**Moshe Soloweszyk — End-to-end business intelligence portfolio project**

![Olist e-commerce analytics project cover](visualizations/olist_project_cover.png)

## Project overview

This project analyzes the Brazilian Olist marketplace to identify opportunities in sales performance, customer behavior, geographic concentration and delivery operations. It combines relational data integration and SQL analysis with a reproducible Python data pipeline, data-quality checks, a dimensional model and a four-page interactive Power BI report.

- **Data:** nine source datasets, 99,441 orders and 112,650 order items.
- **Period:** September 4, 2016 – October 17, 2018.
- **Tools:** Python (pandas), SQL, SQLite, SQLAlchemy, Matplotlib, Power BI Desktop and DAX.

**[View the completed Power BI report (PDF)](powerbi/Olist_Ecommerce_Analytics.pdf)** | **[Open the original Colab notebook](https://colab.research.google.com/drive/189ZFsDsgp0JOu3xnf7RehMpzgqprZazs?usp=sharing)**

## Executive summary

| Business metric | Full-dataset result |
|---|---:|
| Orders | 99,441 |
| Recorded order payments | R$16,008,872.12 |
| Average paid order | R$160.99 |
| Merchandise value | R$13,591,643.70 |
| Unique customers | 96,096 |
| Repeat buyer rate | 3.12% |
| Mean order review score | 4.09 / 5 |
| Five-star share of reviewed orders | 57.84% |
| Delivery completion rate | 97.02% |
| On-time delivery rate | 93.23% |
| Mean delivery duration | 12.56 days |
| Late orders | 6,534 |

### Key findings and recommendations

| Finding | Business implication |
|---|---|
| São Paulo customers accounted for approximately R$6.0M in recorded payments; sellers in São Paulo represented 64.4% of merchandise value (approximately 65% in the dashboard). | Protect the largest market while assessing opportunities to diversify the geographic seller base. |
| Health and beauty, watches and gifts, and bed, bath and table were the leading product categories by merchandise value. | Focus merchandising and seller support on high-value categories, while assessing margin and growth potential separately. |
| Only 2,997 of 96,096 unique customers placed multiple orders during the observed period. | Investigate repeat-purchase opportunities, accounting for differences in customer observation time. |
| On-time orders averaged 4.29/5 in reviews versus 2.27/5 for late orders — a 2.02-point gap. | Prioritize delivery reliability and investigate possible drivers of lower satisfaction. The comparison shows an association, not proof of causation. |
| 6,534 of 96,470 eligible delivered orders were late (6.77%); São Paulo and Rio de Janeiro together accounted for 3,315 late orders. | Prioritize high-volume delivery issues while monitoring on-time rates by customer state. |

## Power BI report

The completed report contains four pages with date-range and customer-state slicers. Both order and item fact tables respond to the shared dimensions. KPI cards, ranked charts, detailed tables and full-dataset insight callouts support executive and operational analysis.

The PDF and images below are static exports of the interactive report built in Power BI Desktop.

### 1. Executive Overview

Marketplace-wide KPIs, monthly recorded payment trends and the ten leading customer states by payment value.

![Executive Overview dashboard: order count, payments, average paid order, delivery rate and payment trends](visualizations/01_executive_overview.png)

### 2. Sales & Geography

Item volumes, merchandise value, average item value, freight, leading product categories, seller states and top sellers.

![Sales and Geography dashboard: merchandise performance by product category and seller geography](visualizations/02_sales_geography.png)

### 3. Customer Experience

Unique customers, repeat buyers, review quality, monthly review trends, review scores by delivery timing and high-volume customer states.

![Customer Experience dashboard: retention and customer satisfaction metrics](visualizations/03_customer_experience.png)

### 4. Delivery Operations

Delivery completion, on-time performance, average delivery days, late orders and state-level prioritization of delivery reliability.

![Delivery Operations dashboard: on-time rates, delivery trends and late orders by state](visualizations/04_delivery_operations.png)

## Technical workflow

1. **Ingest and inspect:** load nine CSV files with pandas and integrate the relational source tables in SQLite using SQLAlchemy.
2. **Analyze:** use SQL joins, common table expressions (CTEs), window functions (LAG and ROW_NUMBER), distinct counts and conditional aggregation to answer business questions.
3. **Validate and transform:** check source row counts, null and duplicate keys, referential matches and payment reconciliation. Aggregate payments, reviews and items separately before joining to the order grain to prevent fan-out and inflated totals.
4. **Prepare BI tables:** export order-grain and item-grain facts plus shared Date and State dimensions using a reproducible Python/SQL pipeline.
5. **Model and visualize:** create single-direction one-to-many relationships, write DAX measures, design interactive report pages and validate unfiltered totals and slicer behavior.

### Data model

![Logical source dataset relationships](visualizations/olist_relational_data_model.png)

The diagram above depicts the logical relationships in the source data. The analytical Power BI model uses two distinct facts and shared dimensions:

| Table | Grain / purpose |
|---|---|
| Orders | One row per order, with aggregated payments, reviews and delivery metrics |
| Items | One row per order item, with merchandise value, freight, seller and category attributes |
| Date | One row per calendar date; filters purchase dates in both facts |
| State | One row per customer state; filters customer geography in both facts |

Relationships run from Date and State to both fact tables (one-to-many, single direction). The two fact tables are not joined directly. Seller state is distinct from customer state; the Sales & Geography page's state slicer filters customer geography.

### Data quality and validation

The export pipeline was run on the actual nine Olist CSV files.

- All tested source business keys were non-null and unique at their intended grain.
- All tested foreign-key matches succeeded.
- The generated facts contained 99,441 orders and 112,650 order items.
- Recorded payments reconciled with the source payment table to the cent (R$0.00 difference).
- Core dashboard measures were compared against generated data, and report slicers were tested in Power BI Desktop.

The original notebook's saved outputs and the later BI dataset are distinguished where metric definitions or scopes differ. The extension includes additional analytical queries and a synthetic-fixture smoke test; the completed dashboard results are derived from the actual generated data.

## Original SQL analysis

The original Colab project examined nine business questions:

- January 2018 five-star order share.
- Customer purchasing trends by year.
- Customer and overall average order values.
- Top five cities by recorded payments.
- Recorded payments by state and year.
- Seller merchandise value, order items, distinct customers and five-star reviews.
- Delivery status by state.
- Leading payment method by product category.
- Approximate straight-line distances between city centroids.

Selected original results: January 2018 had 4,077 orders with at least one five-star review out of 7,269 total orders (56.09%); credit cards ranked first in 73 product categories by distinct orders. These use the original notebook's metric definitions.

![Selected business findings from the original analysis](visualizations/olist_business_findings.png)

## Metric definitions and analysis limitations

- **Recorded payments:** gross recorded order payments, not recognized marketplace revenue or profit. They can include freight and orders with different statuses. Average paid order uses the 99,440 orders with payment records.
- **Merchandise value:** sum of item prices; excludes freight. Item metrics cover all included source item records, not only delivered orders.
- **Customer count:** distinct persistent buyer IDs (`customer_unique_id`), not order-specific customer IDs. The 96,095 paid customers in the original analysis differ from the 96,096 customers overall.
- **Repeat buyer rate:** share of unique customers placing more than one order within the selected filter context; it is not a lifetime retention estimate.
- **Review metrics:** mean order-level review score across reviewed orders; five-star share measures orders with at least one five-star review among 98,673 reviewed orders. The original January 2018 figure uses all orders in that month as the denominator.
- **Delivery rate:** share of all orders marked delivered. **On-time rate:** share delivered on or before the estimated calendar date among delivered orders with both actual and estimated dates (96,470 eligible orders; 8 delivered orders are excluded for missing dates). Average delivery days uses elapsed purchase-to-delivery time for valid delivered records.
- **Date coverage:** the first and last years are incomplete. Some edge months are extremely sparse (September and October 2018 contain just 16 and 4 orders); apparent spikes or declines at the edges of monthly charts should not be interpreted as business trends without considering volume.
- The dashboard insight callouts are full-dataset findings rather than recalculated narratives when slicers change. Table totals on top-N visuals represent the displayed subset.

## Reproduce the project

1. Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and extract the nine CSV files into `data/raw/`. See [data instructions](data/README.md).
2. Install the Python dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Build and audit the analytical data:

   ```bash
   python scripts/build_analytics.py --data-dir data/raw
   ```

   Alternatively, use an existing compatible SQLite database:

   ```bash
   python scripts/build_analytics.py --existing-db /path/to/brazilian_ecommerce.db
   ```

4. Explore the [original Colab notebook](https://colab.research.google.com/drive/189ZFsDsgp0JOu3xnf7RehMpzgqprZazs?usp=sharing) and the [portfolio extension notebook](notebooks/portfolio_extension.ipynb).
5. Rebuild the Power BI model using the generated CSVs, [build guide](powerbi/BUILD_GUIDE.md), [core DAX measures](powerbi/measures.dax) and [report theme](powerbi/olist_theme.json). The completed report additionally includes item-value and delivery-timing calculations. Refer to the report screenshots for the final page designs.

Raw source files, row-level exports and the local database are not required to view the published dashboard images. Obtain the dataset from its source before reproducing the full model.

## Repository structure

| Path | Contents |
|---|---|
| `notebooks/` | Original analysis reference and analytical extension |
| `sql/` | Fact table exports and business queries |
| `scripts/` | Data loading, validation and export pipeline |
| `data/reported_results/` | Aggregate results from the original notebook |
| `powerbi/` | Report PDF, build guide, core DAX measures and theme |
| `visualizations/` | Project graphics and four dashboard images |
| `tests/` | Synthetic fixture pipeline smoke test |

**Project status:** Original SQL analysis, source-data pipeline, four-page Power BI report and dashboard validation completed.

**Author:** Moshe Soloweszyk | [Data analytics portfolio](https://www.datascienceportfol.io/msolowes)
