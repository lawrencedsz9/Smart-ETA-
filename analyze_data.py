"""Analyze historical ETA by courier in the CSV to check for dataset bias.

Run:
    python analyze_data.py
"""
import pandas as pd

df = pd.read_csv('karnataka_deliveries.csv', parse_dates=['order_date','delivery_date'])
df = df[df['order_date'].notna() & df['delivery_date'].notna()]
df['eta_hours'] = (df['delivery_date'] - df['order_date']).dt.total_seconds() / 3600.0
df = df[df['eta_hours'] > 0]

stats = df.groupby('courier')['eta_hours'].agg(['count','mean','median']).sort_values('mean')
print('Per-courier historical ETA (hours):')
print(stats)
