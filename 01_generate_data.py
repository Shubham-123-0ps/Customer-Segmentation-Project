"""
01_generate_data.py
--------------------
Generates a realistic synthetic customer dataset for the
Customer Segmentation Project (Task 2 - Thiranex Internship).

In a real internship submission, you would replace this step
with your company's actual customer / transactions export
(CRM data, e-commerce orders, loyalty program data, etc.).
This script exists so the whole project runs end-to-end with
no external file needed.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

N = 1000  # number of customers

# ---- Demographics ----
customer_id = [f"CUST{i:05d}" for i in range(1, N + 1)]
age = np.random.randint(18, 70, N)
gender = np.random.choice(["Male", "Female"], N, p=[0.49, 0.51])

# ---- Behavioral / RFM-style features ----
# We generate 4 latent customer archetypes so the clusters
# that emerge later are realistic and interpretable:
#   0: Budget shoppers        - low spend, high frequency of small buys
#   1: Premium loyalists      - high spend, high frequency
#   2: Occasional big spenders- low frequency, high ticket size
#   3: At-risk / dormant      - low frequency, low spend, long recency

archetype = np.random.choice([0, 1, 2, 3], N, p=[0.30, 0.25, 0.20, 0.25])

annual_income = np.zeros(N)
spending_score = np.zeros(N)          # 1-100, company's internal score
purchase_frequency = np.zeros(N)      # orders per year
avg_order_value = np.zeros(N)         # in USD
recency_days = np.zeros(N)            # days since last purchase
tenure_months = np.random.randint(1, 72, N)

for i in range(N):
    a = archetype[i]
    if a == 0:  # Budget shoppers
        annual_income[i] = np.random.normal(35000, 8000)
        spending_score[i] = np.random.normal(35, 10)
        purchase_frequency[i] = np.random.normal(14, 3)
        avg_order_value[i] = np.random.normal(25, 8)
        recency_days[i] = np.random.normal(20, 8)
    elif a == 1:  # Premium loyalists
        annual_income[i] = np.random.normal(95000, 15000)
        spending_score[i] = np.random.normal(85, 8)
        purchase_frequency[i] = np.random.normal(18, 4)
        avg_order_value[i] = np.random.normal(140, 30)
        recency_days[i] = np.random.normal(10, 5)
    elif a == 2:  # Occasional big spenders
        annual_income[i] = np.random.normal(78000, 20000)
        spending_score[i] = np.random.normal(65, 12)
        purchase_frequency[i] = np.random.normal(4, 1.5)
        avg_order_value[i] = np.random.normal(220, 45)
        recency_days[i] = np.random.normal(45, 15)
    else:  # At-risk / dormant
        annual_income[i] = np.random.normal(50000, 12000)
        spending_score[i] = np.random.normal(20, 8)
        purchase_frequency[i] = np.random.normal(2, 1)
        avg_order_value[i] = np.random.normal(40, 15)
        recency_days[i] = np.random.normal(150, 40)

# Clip to sensible ranges
annual_income = np.clip(annual_income, 15000, None).round(2)
spending_score = np.clip(spending_score, 1, 100).round(1)
purchase_frequency = np.clip(purchase_frequency, 1, None).round(1)
avg_order_value = np.clip(avg_order_value, 5, None).round(2)
recency_days = np.clip(recency_days, 0, None).round(0).astype(int)

preferred_category = np.random.choice(
    ["Electronics", "Fashion", "Grocery", "Home & Living", "Beauty", "Sports"],
    N,
)

df = pd.DataFrame({
    "CustomerID": customer_id,
    "Age": age,
    "Gender": gender,
    "AnnualIncome": annual_income,
    "SpendingScore": spending_score,
    "PurchaseFrequency": purchase_frequency,   # orders/year
    "AvgOrderValue": avg_order_value,          # $
    "RecencyDays": recency_days,               # days since last order
    "TenureMonths": tenure_months,
    "PreferredCategory": preferred_category,
})

out_path = "customer_data.csv"
df.to_csv(out_path, index=False)
print(f"Generated {len(df)} customer records -> {out_path}")
print(df.head())
