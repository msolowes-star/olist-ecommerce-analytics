# Power BI | Olist Marketplace Performance

## 1. Prepare the model
Use the full export produced by `scripts/build_analytics.py` (see root README). Open Power BI Desktop, choose Get Data > Text/CSV, and import `orders_fact.csv`, `items_fact.csv`, `dim_date.csv` and `dim_state.csv`. Name the queries **Orders**, **Items**, **Date**, and **State**.

In Power Query set purchase_date, delivered_date, estimated_date, and Date[date] to Date; monetary fields and delivery_days to decimal; flags and counts to whole number; identifiers to text. Keep blank payment/review/late values as blanks, not zero. Inspect `quality_checks.csv`.

In Model view create single-direction one-to-many relationships:
- Date[date] (1) → Orders[purchase_date] (*)
- Date[date] (1) → Items[purchase_date] (*)
- State[customer_state] (1) → Orders[customer_state] (*)
- State[customer_state] (1) → Items[customer_state] (*)

Mark Date as the date table. Do NOT relate the two facts directly or duplicate order payments onto items. Use shared Date and State slicers for both fact tables; product/category slicers affect Items only. Use separate visuals or page labels to communicate scope. Import `olist_theme.json` through View > Themes > Browse for themes.

## 2. Add DAX measures
Create measures in Power BI using the expressions in `measures.dax`. Format currency as BRL and percentage measures as percentages. The Repeat Buyer Rate is computed within the selected filter context, not lifetime retention. Seller/category merchandise value excludes freight and is not net company revenue. Clarify all-status vs delivered-only when adding a status slicer.

## 3. Build the pages
| Page | Visuals | Slicers |
|---|---|---|
| Executive overview | Cards: Orders, Recorded Payments, Average Paid Order, Delivery Rate; monthly payments line; orders by state bar | Date, State |
| Sales & geography | Payments by city (Orders), merchandise value by category (Items), goods sold by seller (Items) | Date, State; category slicer on item visuals only |
| Customer experience | Paid Customers, Repeat Buyer Rate, Five-star Share of Reviewed Orders; mean score by late flag; order counts by review score if desired (order-level mean, not raw reviews) | Date, State |
| Delivery operations | Delivery Rate, On-Time Rate, Average Delivery Days, Late Eligible Orders; state chart with eligible counts; compare reviewed orders by lateness | Date, State |

Use page tooltips explaining definitions and data scope. Add a date coverage note (2016 and 2018 are partial), and state that order status is not on-time delivery. Use data source and Colab project references in the report footer.

## 4. Validate
With no filters, compare to saved original outputs: 99,441 orders; R$160.99 average paid order; 97.02% delivered status; 96,095 paid customers. January 2018: 4,077 of 7,269 orders have at least one five-star review (56.09%). Do not treat difference as failure without checking changed scope, exclusions and source coverage. Check monthly payment reconciliation and row counts, verify both facts respond to Date/State, and verify product filters do not change order-grain payment measures.

## 5. Publish
Save an editable .pbix locally. Review all data for redistribution rights first. If sharing is permitted, choose an appropriate publication method and include the report URL or screenshots in the portfolio. Do not present a prototype as a completed Power BI report.

### Quick start without raw data
The `data/reported_results` CSVs are aggregate snapshots from the saved Colab outputs. Import them to create a smaller summary report immediately (no row-level cross-filtering; label accordingly). The full model above is recommended for demonstrating DAX and modelling. The supplied static portfolio images are based on these actual saved results.
