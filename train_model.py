"""Train a simple ETA regression model from `karnataka_deliveries.csv`.

This script:
- Loads the CSV
- Computes target ETA in hours (delivery_date - order_date)
- Encodes features to match the app's `model_columns`
- Trains a RandomForestRegressor and saves to `eta_prediction_model.pkl`

Run:
    python train_model.py

This will overwrite `eta_prediction_model.pkl` in the project root.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import pickle
from datetime import datetime


MODEL_COLUMNS = ['order_month', 'order_dayofweek', 'order_hour', 'origin_pincode_560001', 'origin_pincode_560002', 'origin_pincode_560038', 'origin_pincode_570001', 'origin_pincode_570004', 'origin_pincode_575001', 'origin_pincode_575003', 'origin_pincode_577001', 'origin_pincode_577002', 'origin_pincode_580020', 'origin_pincode_580023', 'destination_pincode_560001', 'destination_pincode_560002', 'destination_pincode_560038', 'destination_pincode_570001', 'destination_pincode_570004', 'destination_pincode_575001', 'destination_pincode_575003', 'destination_pincode_577001', 'destination_pincode_577002', 'destination_pincode_580020', 'destination_pincode_580023', 'courier_Blue Dart', 'courier_DTDC', 'courier_Delhivery', 'courier_Ecom Express', 'courier_Xpressbees', 'weather_Clear', 'weather_Foggy', 'weather_Rainy', 'traffic_High', 'traffic_Low', 'traffic_Medium']


def load_and_prepare(csv_path='karnataka_deliveries.csv'):
    df = pd.read_csv(csv_path, parse_dates=['order_date','delivery_date'], low_memory=False)

    # Filter rows where delivery_date and order_date are available
    df = df[df['order_date'].notna() & df['delivery_date'].notna()]

    # Compute target: ETA in hours
    df['eta_hours'] = (df['delivery_date'] - df['order_date']).dt.total_seconds() / 3600.0

    # Drop rows with negative or zero ETA (if any)
    df = df[df['eta_hours'] > 0]

    # Time features
    df['order_month'] = df['order_date'].dt.month
    df['order_dayofweek'] = df['order_date'].dt.weekday
    df['order_hour'] = df['order_date'].dt.hour

    # Categorical features we care about
    df['origin_pincode'] = df['origin_pincode'].astype(str)
    df['destination_pincode'] = df['destination_pincode'].astype(str)
    df['courier'] = df['courier'].astype(str)
    df['weather'] = df['weather'].astype(str)
    df['traffic'] = df['traffic'].astype(str)

    # Create one-hot encoding for the features used in MODEL_COLUMNS
    X = pd.DataFrame(0, index=df.index, columns=MODEL_COLUMNS)

    X['order_month'] = df['order_month']
    X['order_dayofweek'] = df['order_dayofweek']
    X['order_hour'] = df['order_hour']

    # origin/destination pincodes: only set those present in MODEL_COLUMNS
    for col in MODEL_COLUMNS:
        if col.startswith('origin_pincode_'):
            pin = col.replace('origin_pincode_', '')
            X.loc[df['origin_pincode'] == pin, col] = 1
        if col.startswith('destination_pincode_'):
            pin = col.replace('destination_pincode_', '')
            X.loc[df['destination_pincode'] == pin, col] = 1

    # courier one-hot
    for courier in ['Blue Dart','DTDC','Delhivery','Ecom Express','Xpressbees']:
        col = f'courier_{courier}'
        X.loc[df['courier'] == courier, col] = 1

    # weather and traffic
    for weather in ['Clear','Foggy','Rainy']:
        col = f'weather_{weather}'
        X.loc[df['weather'] == weather, col] = 1

    for traffic in ['High','Low','Medium']:
        col = f'traffic_{traffic}'
        X.loc[df['traffic'] == traffic, col] = 1

    y = df['eta_hours'].values

    return X, y, df


def train_and_save(X, y, out_path='eta_prediction_model.pkl'):
    # split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # simple model
    model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    # evaluate
    preds = model.predict(X_test)
    # older sklearn may not support `squared` kwarg; compute RMSE manually
    mse = mean_squared_error(y_test, preds)
    rmse = float(np.sqrt(mse))
    print(f"Trained RandomForestRegressor — test RMSE (hours): {rmse:.3f}")

    # save
    with open(out_path, 'wb') as f:
        pickle.dump(model, f)

    print(f"Saved model to {out_path}")


def sample_predictions(X, model, n=5):
    idx = np.random.choice(X.index, size=n, replace=False)
    sample = X.loc[idx]
    preds = model.predict(sample)
    return pd.DataFrame({'idx': idx, 'pred_hours': preds}).set_index('idx')


if __name__ == '__main__':
    print('Loading and preparing data...')
    X, y, df = load_and_prepare()
    print(f'Dataset prepared — {len(X)} rows available')

    # Train
    train_and_save(X, y)

    # Quick sanity check: load model and show a few predictions
    with open('eta_prediction_model.pkl', 'rb') as f:
        model = pickle.load(f)
    sample = sample_predictions(X, model, n=6)
    print('Sample model predictions (hours):')
    print(sample)
