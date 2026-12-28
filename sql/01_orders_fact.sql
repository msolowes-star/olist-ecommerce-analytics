-- Grain: one row per order. Preaggregate child tables before joining.
WITH pay AS (
  SELECT order_id, SUM(payment_value) AS payment_brl, COUNT(*) AS payment_rows
  FROM olist_order_payments GROUP BY order_id
), reviews AS (
  SELECT order_id, AVG(review_score) AS mean_review_score,
         MAX(CASE WHEN review_score=5 THEN 1 WHEN review_score IS NOT NULL THEN 0 ELSE NULL END) AS has_five_star,
         COUNT(review_score) AS review_count
  FROM olist_order_reviews GROUP BY order_id
), items AS (
  SELECT order_id, COUNT(*) AS item_count, SUM(price) AS merchandise_brl,
         SUM(freight_value) AS freight_brl
  FROM olist_order_items GROUP BY order_id
)
SELECT o.order_id, o.customer_id, c.customer_unique_id,
       c.customer_city, c.customer_state, o.order_status,
       DATE(o.order_purchase_timestamp) AS purchase_date,
       DATE(o.order_delivered_customer_date) AS delivered_date,
       DATE(o.order_estimated_delivery_date) AS estimated_date,
       p.payment_brl, COALESCE(p.payment_rows,0) AS payment_rows,
       COALESCE(i.item_count,0) AS item_count, i.merchandise_brl, i.freight_brl,
       r.mean_review_score, r.has_five_star, COALESCE(r.review_count,0) AS review_count,
       CASE WHEN o.order_status='delivered' THEN 1 ELSE 0 END AS delivered_flag,
       CASE WHEN o.order_status='delivered'
              AND o.order_delivered_customer_date IS NOT NULL
              AND o.order_estimated_delivery_date IS NOT NULL
            THEN CASE WHEN DATE(o.order_delivered_customer_date) > DATE(o.order_estimated_delivery_date)
                      THEN 1 ELSE 0 END ELSE NULL END AS late_flag,
       CASE WHEN o.order_status='delivered'
              AND o.order_delivered_customer_date IS NOT NULL
              AND o.order_purchase_timestamp IS NOT NULL
              AND julianday(o.order_delivered_customer_date)>=julianday(o.order_purchase_timestamp)
            THEN julianday(o.order_delivered_customer_date)-julianday(o.order_purchase_timestamp)
            ELSE NULL END AS delivery_days
FROM olist_orders o
LEFT JOIN olist_customers c ON o.customer_id=c.customer_id
LEFT JOIN pay p ON o.order_id=p.order_id
LEFT JOIN reviews r ON o.order_id=r.order_id
LEFT JOIN items i ON o.order_id=i.order_id;
