"""Smoke test with invented orders; this does not validate actual Olist results."""
import sys,sqlite3,tempfile
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_analytics import build
def test():
 with tempfile.TemporaryDirectory() as d,sqlite3.connect(':memory:') as conn:
  def put(name,cols,rows):pd.DataFrame(rows,columns=cols).to_sql(name,conn,index=False)
  put('olist_orders',['order_id','customer_id','order_status','order_purchase_timestamp','order_delivered_customer_date','order_estimated_delivery_date'],[
      ['o1','c1','delivered','2017-01-01','2017-01-03','2017-01-04'],
      ['o2','c2','delivered','2018-01-01','2018-01-07','2018-01-04'],
      ['o3','c3','canceled','2018-01-02',None,None]])
  put('olist_customers',['customer_id','customer_unique_id','customer_city','customer_state'],[['c1','u1','a','SP'],['c2','u1','a','SP'],['c3','u2','b','RJ']])
  put('olist_sellers',['seller_id','seller_city','seller_state'],[['s1','a','SP']])
  put('olist_products_dataset',['product_id','product_category_name'],[['p1','test']])
  put('product_category_name_translation',['product_category_name','product_category_name_english'],[['test','test']])
  put('olist_geolocation',['geolocation_zip_code_prefix'],[[123],[123]])
  put('olist_order_items',['order_id','order_item_id','product_id','seller_id','price','freight_value'],[['o1',1,'p1','s1',40.,5.],['o1',2,'p1','s1',50.,5.],['o2',1,'p1','s1',25.,5.]])
  put('olist_order_payments',['order_id','payment_sequential','payment_value'],[['o1',1,70.],['o1',2,30.],['o2',1,30.]])
  put('olist_order_reviews',['order_id','review_id','review_score'],[['o1','r1',5],['o1','r2',4],['o2','r3',2]])
  r=build(conn,Path(d))
  assert r['orders']==3 and r['items']==3
  assert r['recorded_payments_brl']==130 and r['average_paid_order_brl']==65
  assert r['paid_orders']==2 and r['repeat_buyers']==1 and r['customers']==2
  assert r['late_eligible_orders']==2 and r['on_time_rate']==.5
  for statement in (ROOT/'sql/03_business_queries.sql').read_text().split(';'):
   # only split semicolon-delimited SQL; the file's comments must not contain semicolons.
   if any(line.strip() and not line.lstrip().startswith('--') for line in statement.splitlines()):
    pd.read_sql_query(statement,conn)
  print('Synthetic smoke test passed: split payments, multiple items/reviews, missed delivery, repeat customers, SQL queries.')
if __name__=='__main__':test()
