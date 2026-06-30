"""Create a balanced dataset by shifting delivery times so each courier's mean ETA equals the overall mean.

This is a demo-only transformation to remove historical courier advantage and is intentionally
artificial — it changes `delivery_date` values to increase/decrease ETAs for certain couriers.

Output: `karnataka_deliveries_balanced.csv`
"""
import pandas as pd
from datetime import timedelta

IN = 'karnataka_deliveries.csv'
OUT = 'karnataka_deliveries_balanced.csv'

df = pd.read_csv(IN, parse_dates=['order_date','delivery_date'], low_memory=False)
df = df[df['order_date'].notna() & df['delivery_date'].notna()].copy()
df['eta_hours'] = (df['delivery_date'] - df['order_date']).dt.total_seconds() / 3600.0
df = df[df['eta_hours'] > 0]

overall_mean = df['eta_hours'].mean()
courier_means = df.groupby('courier')['eta_hours'].mean()

print('Overall mean ETA (hours):', overall_mean)
print('Per-courier means before adjustment:')
print(courier_means)

# We'll shift delivery_date for rows of each courier by delta_hours = overall_mean - courier_mean
# so after transformation, every courier will have mean approx equal to overall_mean.
adjusted = df.copy()
adjusted['delta_hours'] = adjusted['courier'].map(lambda c: overall_mean - courier_means.loc[c])

# Apply the shift to delivery_date
adjusted['delivery_date'] = adjusted.apply(lambda r: r['delivery_date'] + pd.Timedelta(hours=float(r['delta_hours'])), axis=1)

# Recompute ETA
adjusted['eta_hours_new'] = (adjusted['delivery_date'] - adjusted['order_date']).dt.total_seconds() / 3600.0

print('\nPer-courier means after adjustment:')
print(adjusted.groupby('courier')['eta_hours_new'].mean())

# Save balanced CSV (keep original columns but updated delivery_date)
save_cols = [c for c in df.columns if c in adjusted.columns]
adjusted.to_csv(OUT, index=False)
print(f"Saved balanced dataset to {OUT}")
