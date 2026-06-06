import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

# تعديل العدد لـ 200 ألف
n = 200000
np.random.seed(42)

base_date = datetime(2026, 1, 1)
dates = []
for i in range(n):
    random_days = int(np.random.randint(0, 150))
    dates.append(base_date + timedelta(days=random_days))

customer_ids = []
customer_names = []
for i in range(n):
    customer_ids.append(f"REG-{np.random.randint(1000, 10000)}") # وسعنا المدى عشان يستوعب العدد
    customer_names.append(f"شركة الرواد رقم {np.random.randint(1, 50)}")

iscore_score = np.random.choice([750, 600, 450, np.nan], size=n, p=[0.5, 0.3, 0.1, 0.1])
branch_name = np.random.choice(['فرع التجمع', 'فرع الإسكندرية', 'فرع أكتوبر'], size=n)
product_name = np.random.choice(['Financial Lease', 'Factoring', 'Consumer Finance', 'Fact0ring_Err', None], size=n, p=[0.4, 0.3, 0.2, 0.05, 0.05])
sector = np.random.choice(['العقارات والمقاولات', 'النقل واللوجستيات', 'الأغذية والمشروبات'], size=n)
funded_amount = np.random.choice([20000000, 50000, np.nan, 999999999], size=n, p=[0.5, 0.4, 0.08, 0.02])
interest_rate = np.random.uniform(0.22, 0.36, size=n)
tenure_months = np.random.choice([12, 36, 60], size=n)
paid_installments = np.random.randint(0, 12, size=n)
dpd = np.random.choice([0, 10, 45, 120], size=n, p=[0.65, 0.15, 0.12, 0.08])

df = pd.DataFrame({
    'customer_id': customer_ids,
    'customer_name': customer_names,
    'iscore_score': iscore_score,
    'branch_name': branch_name,
    'product_name': product_name,
    'sector': sector,
    'funded_amount': funded_amount,
    'interest_rate': interest_rate,
    'tenure_months': tenure_months,
    'paid_installments': paid_installments,
    'dpd': dpd,
    'snapshot_date': dates
})

# تكرار 5000 سطر عشوائي لتجربة التنظيف بكثافة
df_dup = df.sample(n=5000)
df = pd.concat([df, df_dup], ignore_index=True)

os.makedirs("./data/landing_zone/", exist_ok=True)
df.to_csv("./data/landing_zone/incremental_raw_data.csv", index=False, encoding='utf-8-sig')
print("Done generating 205,000 rows of raw data.")