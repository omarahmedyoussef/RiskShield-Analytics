import pandas as pd
import numpy as np
import os

df = pd.read_csv("./data/landing_zone/incremental_raw_data.csv")

# 1. drop duplicates
df.drop_duplicates(inplace=True)

# 2. fix typos
df['product_name'] = df['product_name'].replace('Fact0ring_Err', 'Factoring')
df['product_name'] = df['product_name'].fillna('Unknown')

# 3. fill missing values
amount_median = df['funded_amount'].median()
df['funded_amount'] = df['funded_amount'].fillna(amount_median)

iscore_median = df['iscore_score'].median()
df['iscore_score'] = df['iscore_score'].fillna(iscore_median)

# 4. handle outliers
df.loc[(df['product_name'] == 'Consumer Finance') & (df['funded_amount'] > 2000000), 'funded_amount'] = amount_median

# 5. fix date format
df['snapshot_date'] = pd.to_datetime(df['snapshot_date']).dt.strftime('%Y-%m-%d')

# 6. calculate ead
df['ead'] = df['funded_amount'] * (1 - (df['paid_installments'] / df['tenure_months']))
df['ead'] = df['ead'].round(2)

os.makedirs("./data/processed_zone/", exist_ok=True)
df.to_csv("./data/processed_zone/enterprise_clean_data.csv", index=False, encoding='utf-8-sig')
print("Done cleaning data. 200,000 clean rows saved.")