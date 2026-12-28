# Reported aggregate outputs
These five CSVs reproduce saved, displayed aggregate results from the original linked Colab notebook (not an independent dataset rerun). They can be imported immediately into Power BI, separately from the full export pipeline.

- `annual_orders.csv`: source order activity and annual distinct buyers. Do not sum yearly distinct buyers (repeat customers may appear in multiple years).
- `state_payments.csv`: payments by state, including shipping where present, all order statuses; sums reconcile to R$16,008,872.12.
- `state_delivery.csv`: delivered order status; state counts reconcile to 99,441 orders and 96,478 delivered. Use a weighted delivered rate, not an average of state percentages.
- `top_cities.csv`: five cities ranked by recorded order payments, not a complete city list.
- `kpis.csv`: saved headline results and definitions.

2016 and 2018 are partial calendar years. These aggregate snapshots cannot calculate row-level repeat-buyer rates, on-time delivery, or review relationships.
