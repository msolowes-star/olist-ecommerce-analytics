-- Grain: one row per (order_id, order_item_id).
-- Do not join raw payments onto items; payments belong to the order grain.
SELECT i.order_id, i.order_item_id, i.product_id, i.seller_id,
       COALESCE(t.product_category_name_english,p.product_category_name,'Unknown') AS product_category,
       s.seller_city,s.seller_state, i.price AS merchandise_brl,i.freight_value AS freight_brl,
       DATE(o.order_purchase_timestamp) AS purchase_date,
       o.order_status, c.customer_state, c.customer_unique_id
FROM olist_order_items i
LEFT JOIN olist_orders o ON i.order_id=o.order_id
LEFT JOIN olist_customers c ON o.customer_id=c.customer_id
LEFT JOIN olist_products_dataset p ON i.product_id=p.product_id
LEFT JOIN product_category_name_translation t ON p.product_category_name=t.product_category_name
LEFT JOIN olist_sellers s ON i.seller_id=s.seller_id;
