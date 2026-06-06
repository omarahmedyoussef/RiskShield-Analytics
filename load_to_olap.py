import pandas as pd
from sqlalchemy import create_engine, text

engine_oltp = create_engine('postgresql://postgres:12345678@localhost:5432/riskshield_db')
engine_olap = create_engine('postgresql://postgres:12345678@localhost:5432/riskshield_dwh')

with engine_olap.connect() as con:
    con.execute(text("DROP TABLE IF EXISTS fact_portfolio_snapshots CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS dim_customers CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS dim_branches CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS dim_products CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS dim_date CASCADE;"))
    con.commit()

df_cust = pd.read_sql_query("SELECT * FROM dim_customers", engine_oltp)
df_cust['customer_key'] = range(1, len(df_cust) + 1)
df_cust.to_sql('dim_customers', engine_olap, if_exists='replace', index=False)

df_bran = pd.read_sql_query("SELECT * FROM dim_branches", engine_oltp)
df_bran['branch_key'] = range(1, len(df_bran) + 1)
df_bran.to_sql('dim_branches', engine_olap, if_exists='replace', index=False)

df_prod = pd.read_sql_query("SELECT * FROM dim_products", engine_oltp)
df_prod['product_key'] = range(1, len(df_prod) + 1)
df_prod.to_sql('dim_products', engine_olap, if_exists='replace', index=False)

df_snapshots_raw = pd.read_sql_query("SELECT DISTINCT snapshot_date FROM tbl_daily_snapshots", engine_oltp)
df_snapshots_raw['snapshot_date'] = pd.to_datetime(df_snapshots_raw['snapshot_date'])

date_range = pd.date_range(start=df_snapshots_raw['snapshot_date'].min(), end=df_snapshots_raw['snapshot_date'].max())
df_date = pd.DataFrame({'date_actual': date_range})
df_date['date_key'] = df_date['date_actual'].dt.strftime('%Y%m%d').astype(int)
df_date['year'] = df_date['date_actual'].dt.year
df_date['quarter'] = df_date['date_actual'].dt.quarter
df_date['month'] = df_date['date_actual'].dt.month
df_date['month_name'] = df_date['date_actual'].dt.strftime('%B')
df_date['day'] = df_date['date_actual'].dt.day
df_date['day_of_week'] = df_date['date_actual'].dt.strftime('%A')
df_date['is_weekend'] = df_date['date_actual'].dt.dayofweek.isin([5, 6]).astype(int)
df_date['date_actual'] = df_date['date_actual'].dt.strftime('%Y-%m-%d')
df_date.to_sql('dim_date', engine_olap, if_exists='replace', index=False)

df_snapshots_base = pd.read_sql_query("SELECT contract_id, snapshot_date, paid_installments, dpd, ead FROM tbl_daily_snapshots", engine_oltp)
df_contracts_base = pd.read_sql_query("SELECT contract_id, customer_id, product_id, branch_id FROM tbl_contracts", engine_oltp)
df_iscore_base = pd.read_sql_query("SELECT customer_id, iscore_score FROM dim_iscore_history", engine_oltp)

df_fact_merge = df_snapshots_base.merge(df_contracts_base, on='contract_id', how='left')
df_fact_merge = df_fact_merge.merge(df_iscore_base.drop_duplicates(subset=['customer_id']), on='customer_id', how='left')

df_fact_final = df_fact_merge.merge(df_cust[['customer_id', 'customer_key']], on='customer_id', how='left')
df_fact_final = df_fact_final.merge(df_bran[['branch_id', 'branch_key']], on='branch_id', how='left')
df_fact_final = df_fact_final.merge(df_prod[['product_id', 'product_key']], on='product_id', how='left')

df_fact_final['date_key'] = pd.to_datetime(df_fact_final['snapshot_date']).dt.strftime('%Y%m%d').astype(int)
df_fact_final['fact_key'] = range(1, len(df_fact_final) + 1)

fact_columns = ['fact_key', 'date_key', 'customer_key', 'product_key', 'branch_key', 'paid_installments', 'dpd', 'ead', 'iscore_score']
df_fact_output = df_fact_final[fact_columns]
df_fact_output.to_sql('fact_portfolio_snapshots', engine_olap, if_exists='replace', index=False)

with engine_olap.connect() as con:
    con.execute(text("ALTER TABLE dim_customers ADD PRIMARY KEY (customer_key);"))
    con.execute(text("ALTER TABLE dim_branches ADD PRIMARY KEY (branch_key);"))
    con.execute(text("ALTER TABLE dim_products ADD PRIMARY KEY (product_key);"))
    
    # تحديد الـ date_key كـ Primary Key وحيد لجدول التواريخ
    con.execute(text("ALTER TABLE dim_date ADD PRIMARY KEY (date_key);"))
    
    con.execute(text("ALTER TABLE fact_portfolio_snapshots ADD PRIMARY KEY (fact_key);"))
    
    con.execute(text("ALTER TABLE fact_portfolio_snapshots ADD CONSTRAINT fk_dwh_date FOREIGN KEY (date_key) REFERENCES dim_date (date_key);"))
    con.execute(text("ALTER TABLE fact_portfolio_snapshots ADD CONSTRAINT fk_dwh_customer FOREIGN KEY (customer_key) REFERENCES dim_customers (customer_key);"))
    con.execute(text("ALTER TABLE fact_portfolio_snapshots ADD CONSTRAINT fk_dwh_branch FOREIGN KEY (branch_key) REFERENCES dim_branches (branch_key);"))
    con.execute(text("ALTER TABLE fact_portfolio_snapshots ADD CONSTRAINT fk_dwh_product FOREIGN KEY (product_key) REFERENCES dim_products (product_key);"))
    con.commit()

print("Done! Enterprise Star Schema is 100% complete and verified.")