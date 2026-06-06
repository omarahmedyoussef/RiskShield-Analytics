import pandas as pd
from sqlalchemy import create_engine, text

df = pd.read_csv("./data/processed_zone/enterprise_clean_data.csv")
engine = create_engine('postgresql://postgres:12345678@localhost:5432/riskshield_db')

with engine.connect() as con:
    con.execute(text("DROP TABLE IF EXISTS tbl_daily_snapshots CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS dim_iscore_history CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS tbl_contracts CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS dim_customers CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS dim_branches CASCADE;"))
    con.execute(text("DROP TABLE IF EXISTS dim_products CASCADE;"))
    con.commit()

df_customers = df[['customer_id', 'customer_name']].drop_duplicates(subset=['customer_id'])
df_customers.to_sql('dim_customers', engine, if_exists='replace', index=False)

df_branches = df[['branch_name']].drop_duplicates().reset_index(drop=True)
df_branches['branch_id'] = df_branches.index + 1
df_branches.to_sql('dim_branches', engine, if_exists='replace', index=False)

df_products = df[['product_name', 'sector']].drop_duplicates().reset_index(drop=True)
df_products['product_id'] = df_products.index + 1
df_products.to_sql('dim_products', engine, if_exists='replace', index=False)

df = df.merge(df_branches, on='branch_name', how='left')
df = df.merge(df_products, on=['product_name', 'sector'], how='left')

df['contract_id'] = df.index + 1

df_contracts = df[['contract_id', 'customer_id', 'product_id', 'branch_id', 'funded_amount', 'interest_rate', 'tenure_months']]
df_contracts.to_sql('tbl_contracts', engine, if_exists='replace', index=False)

df_snapshots = df[['contract_id', 'snapshot_date', 'paid_installments', 'dpd', 'ead']]
df_snapshots.to_sql('tbl_daily_snapshots', engine, if_exists='replace', index=False)

df_iscore = df[['customer_id', 'iscore_score', 'snapshot_date']]
df_iscore.to_sql('dim_iscore_history', engine, if_exists='replace', index=False)

with engine.connect() as con:
    con.execute(text("ALTER TABLE dim_customers ADD PRIMARY KEY (customer_id);"))
    con.execute(text("ALTER TABLE dim_branches ADD PRIMARY KEY (branch_id);"))
    con.execute(text("ALTER TABLE dim_products ADD PRIMARY KEY (product_id);"))
    con.execute(text("ALTER TABLE tbl_contracts ADD PRIMARY KEY (contract_id);"))
    
    con.execute(text("ALTER TABLE tbl_contracts ADD CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES dim_customers (customer_id);"))
    con.execute(text("ALTER TABLE tbl_contracts ADD CONSTRAINT fk_branch FOREIGN KEY (branch_id) REFERENCES dim_branches (branch_id);"))
    con.execute(text("ALTER TABLE tbl_contracts ADD CONSTRAINT fk_product FOREIGN KEY (product_id) REFERENCES dim_products (product_id);"))
    
    con.execute(text("ALTER TABLE tbl_daily_snapshots ADD CONSTRAINT fk_contract FOREIGN KEY (contract_id) REFERENCES tbl_contracts (contract_id);"))
    con.execute(text("ALTER TABLE dim_iscore_history ADD CONSTRAINT fk_iscore_customer FOREIGN KEY (customer_id) REFERENCES dim_customers (customer_id);"))
    con.commit()

print("Done loading data and schemas are fully linked with Constraints!")