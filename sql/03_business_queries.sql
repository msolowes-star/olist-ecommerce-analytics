-- Examples operating on the generated orders_fact and items_fact SQLite tables.
-- These improve upon the original notebook — results depend on the actual source data.

-- 1. Monthly order activity and recorded payments (all statuses)
SELECT strftime('%Y-%m',purchase_date) AS month,
       COUNT(*) AS orders, COUNT(DISTINCT customer_unique_id) AS unique_customers,
       ROUND(SUM(payment_brl),2) AS payment_brl,
       ROUND(AVG(payment_brl),2) AS average_paid_order_brl
FROM orders_fact WHERE purchase_date IS NOT NULL GROUP BY month ORDER BY month;

-- 2. Comparable Jan–Aug periods (2017 and 2018), if complete — check coverage first.
WITH yearly AS (
 SELECT strftime('%Y',purchase_date) AS yr, COUNT(*) AS orders
 FROM orders_fact
 WHERE strftime('%Y',purchase_date) IN ('2017','2018')
   AND strftime('%m',purchase_date) BETWEEN '01' AND '08'
 GROUP BY yr
)
SELECT yr, orders, LAG(orders) OVER (ORDER BY yr) AS prior_orders,
       ROUND(100.0*(orders-LAG(orders) OVER (ORDER BY yr))
          / NULLIF(LAG(orders) OVER (ORDER BY yr),0),2) AS growth_pct
FROM yearly;

-- 3. Repeat buyers: distinct customer_unique_id, not order-specific customer_id.
WITH customers AS (
 SELECT customer_unique_id, COUNT(*) AS orders
 FROM orders_fact WHERE customer_unique_id IS NOT NULL
 GROUP BY customer_unique_id
)
SELECT COUNT(*) AS customers, SUM(CASE WHEN orders>1 THEN 1 ELSE 0 END) AS repeat_buyers,
 ROUND(100.0*SUM(CASE WHEN orders>1 THEN 1 ELSE 0 END)/NULLIF(COUNT(*),0),2) AS repeat_buyer_pct
FROM customers;

-- 4. Is lateness associated with customer reviews? Not causal.
SELECT late_flag,COUNT(*) AS eligible_orders,
       COUNT(mean_review_score) AS reviewed_orders,
       ROUND(AVG(mean_review_score),2) AS avg_order_review,
       ROUND(100.0*AVG(has_five_star),2) AS five_star_pct_of_reviewed
FROM orders_fact WHERE late_flag IS NOT NULL GROUP BY late_flag;

-- 5. Seller rank across all sellers (not only top 10 by merchandise value).
WITH seller AS (
 SELECT seller_id,COUNT(*) AS items, SUM(merchandise_brl) AS sales,
        COUNT(DISTINCT customer_unique_id) AS customers
 FROM items_fact WHERE seller_id IS NOT NULL GROUP BY seller_id
)
SELECT *,DENSE_RANK() OVER(ORDER BY sales DESC) AS merchandise_rank,
 DENSE_RANK() OVER(ORDER BY items DESC) AS item_rank FROM seller
ORDER BY merchandise_rank;

-- 6. Category-level merchandise sales excluding freight.
SELECT product_category,COUNT(*) AS items,COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(merchandise_brl),2) AS merchandise_brl
FROM items_fact GROUP BY product_category ORDER BY merchandise_brl DESC;
