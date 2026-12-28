"""Import Olist CSVs or reuse an existing SQLite database, validate grain, export BI tables."""
from pathlib import Path
import argparse, json, sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    'olist_customers': 'olist_customers_dataset.csv',
    'olist_sellers': 'olist_sellers_dataset.csv',
    'olist_order_reviews': 'olist_order_reviews_dataset.csv',
    'olist_order_items': 'olist_order_items_dataset.csv',
    'olist_products_dataset': 'olist_products_dataset.csv',
    'olist_geolocation': 'olist_geolocation_dataset.csv',
    'product_category_name_translation': 'product_category_name_translation.csv',
    'olist_orders': 'olist_orders_dataset.csv',
    'olist_order_payments': 'olist_order_payments_dataset.csv',
}
KEYS = {
    'olist_orders':['order_id'], 'olist_customers':['customer_id'],
    'olist_sellers':['seller_id'], 'olist_products_dataset':['product_id'],
    'product_category_name_translation':['product_category_name'],
    'olist_order_items':['order_id','order_item_id'],
    'olist_order_payments':['order_id','payment_sequential'],
}
REFERENCES = [
    ('olist_orders','customer_id','olist_customers','customer_id'),
    ('olist_order_items','order_id','olist_orders','order_id'),
    ('olist_order_items','product_id','olist_products_dataset','product_id'),
    ('olist_order_items','seller_id','olist_sellers','seller_id'),
    ('olist_order_payments','order_id','olist_orders','order_id'),
    ('olist_order_reviews','order_id','olist_orders','order_id'),
]
def import_csvs(conn, data_dir):
    found={}
    for table, filename in SOURCES.items():
        paths=sorted(p for p in Path(data_dir).rglob(filename) if p.is_file())
        if len(paths)!=1: raise ValueError(f'Expected one {filename}, found {len(paths)}')
        found[table]=paths[0]
    for table,path in found.items():
        df=pd.read_csv(path,low_memory=False)
        df.to_sql(table,conn,index=False,if_exists='replace')
        print(f'{table}: {len(df):,} rows')

def audit(conn):
    rows=[]
    available={r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    missing=set(SOURCES)-available
    if missing: raise ValueError(f'Missing tables: {sorted(missing)}')
    for t in SOURCES:
        count=conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]
        rows.append({'table':t,'rows':count,'check':'row_count','issues':0})
    for table,cols in KEYS.items():
        key=', '.join(cols)
        nulls=conn.execute(f'SELECT COUNT(*) FROM {table} WHERE '+ ' OR '.join(c+' IS NULL' for c in cols)).fetchone()[0]
        dupes=conn.execute(f'SELECT COALESCE(SUM(n-1),0) FROM (SELECT COUNT(*) n FROM {table} GROUP BY {key} HAVING COUNT(*)>1)').fetchone()[0]
        rows += [{'table':table,'rows':None,'check':'null key: '+key,'issues':nulls},
                 {'table':table,'rows':None,'check':'duplicate key: '+key,'issues':dupes}]
    for child,fk,parent,pk in REFERENCES:
        bad=conn.execute(f'SELECT COUNT(*) FROM {child} c LEFT JOIN {parent} p ON c.{fk}=p.{pk} WHERE c.{fk} IS NOT NULL AND p.{pk} IS NULL').fetchone()[0]
        rows.append({'table':child,'rows':None,'check':f'unmatched {fk} -> {parent}','issues':bad})
    return pd.DataFrame(rows)

def build(conn,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    checks=audit(conn); checks.to_csv(out/'quality_checks.csv',index=False)
    if checks.loc[checks.check.str.startswith(('duplicate key','null key')),'issues'].sum():
        raise ValueError('Key-grain checks failed; inspect quality_checks.csv before proceeding.')
    if checks.loc[checks.check.str.startswith('unmatched'),'issues'].sum():
        print('Warning: unmatched foreign references found; inspect quality_checks.csv.')
    orders=pd.read_sql_query((ROOT/'sql/01_orders_fact.sql').read_text(),conn)
    items=pd.read_sql_query((ROOT/'sql/02_items_fact.sql').read_text(),conn)
    source_orders=conn.execute('SELECT COUNT(*) FROM olist_orders').fetchone()[0]
    source_items=conn.execute('SELECT COUNT(*) FROM olist_order_items').fetchone()[0]
    assert len(orders)==source_orders and orders.order_id.is_unique, 'Order grain changed'
    assert len(items)==source_items and not items.duplicated(['order_id','order_item_id']).any(), 'Item grain changed'
    source_pay=conn.execute('SELECT SUM(payment_value) FROM olist_order_payments').fetchone()[0] or 0
    exported_pay=float(orders.payment_brl.sum())
    if abs(source_pay-exported_pay)>.01: print(f'WARNING: payment reconciliation difference {source_pay-exported_pay:,.2f} BRL (check unmatched payments)')
    orders.to_csv(out/'orders_fact.csv',index=False)
    items.to_csv(out/'items_fact.csv',index=False)
    orders.to_sql('orders_fact',conn,index=False,if_exists='replace')
    items.to_sql('items_fact',conn,index=False,if_exists='replace')
    # A shared date table and customer-state dimension enable single-direction filters on both facts.
    dates=pd.to_datetime(orders.purchase_date,errors='coerce').dropna()
    if not dates.empty:
        d=pd.date_range(dates.min(),dates.max(),freq='D')
        pd.DataFrame({'date':d.strftime('%Y-%m-%d'),'year':d.year,'month_num':d.month,'year_month':d.strftime('%Y-%m')}).to_csv(out/'dim_date.csv',index=False)
    states=pd.concat([orders.customer_state,items.customer_state]).dropna().drop_duplicates().sort_values()
    states.to_frame(name='customer_state').to_csv(out/'dim_state.csv',index=False)
    eligible=orders.late_flag.notna()
    buyer_counts=orders.dropna(subset=['customer_unique_id']).groupby('customer_unique_id').order_id.nunique()
    report={'orders':len(orders),'items':len(items),'paid_orders':int(orders.payment_brl.notna().sum()),
        'recorded_payments_brl':round(exported_pay,2),
        'payment_reconciliation_difference_brl':round(source_pay-exported_pay,2),
        'average_paid_order_brl':round(float(orders.payment_brl.mean()),2) if orders.payment_brl.notna().any() else None,
        'delivered_rate':round(float(orders.delivered_flag.mean()),6) if len(orders) else None,
        'late_eligible_orders':int(eligible.sum()),
        'on_time_rate':round(float(1-orders.loc[eligible,'late_flag'].mean()),6) if eligible.any() else None,
        'customers':len(buyer_counts),'repeat_buyers':int((buyer_counts>1).sum()),
        'start_date':str(dates.min().date()) if not dates.empty else None,
        'end_date':str(dates.max().date()) if not dates.empty else None}
    (out/'kpi_summary.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--data-dir',type=Path,help='Directory containing the nine Olist CSVs')
    group.add_argument('--existing-db',type=Path,help='Existing SQLite source database; copied first, never overwritten')
    p.add_argument('--output-dir',type=Path,default=ROOT/'data/generated')
    args=p.parse_args()
    out=args.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
    db=out/'analytics.sqlite'
    if args.existing_db:
        src=args.existing_db.resolve()
        if not src.is_file():raise FileNotFoundError(src)
        if src==db:raise ValueError('Choose a separate output directory from existing database.')
        with sqlite3.connect(src.as_uri()+'?mode=ro',uri=True) as original,sqlite3.connect(db) as copy:
            original.backup(copy)
    with sqlite3.connect(db) as conn:
        if args.data_dir:import_csvs(conn,args.data_dir)
        build(conn,out)
if __name__=='__main__':main()
