"""Train a model from the balanced dataset produced by `modify_dataset.py`.

Creates `eta_prediction_model_balanced.pkl` in project root.
"""
from train_model import load_and_prepare, train_and_save


if __name__ == '__main__':
    csv_path = 'karnataka_deliveries_balanced.csv'
    print('Loading balanced dataset...')
    X, y, df = load_and_prepare(csv_path)
    print(f'Ready to train on {len(X)} rows')
    train_and_save(X, y, out_path='eta_prediction_model_balanced.pkl')
