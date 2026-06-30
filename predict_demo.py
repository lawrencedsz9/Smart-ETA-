"""Small demo to load `eta_prediction_model.pkl` and print predicted ETAs for sample inputs.

Run:
    python predict_demo.py

This mirrors the Flask/Streamlit feature encoding so you can verify predictions without starting the UI.
"""
import pickle
import pandas as pd
from datetime import datetime

MODEL_COLUMNS = ['order_month', 'order_dayofweek', 'order_hour', 'origin_pincode_560001', 'origin_pincode_560002', 'origin_pincode_560038', 'origin_pincode_570001', 'origin_pincode_570004', 'origin_pincode_575001', 'origin_pincode_575003', 'origin_pincode_577001', 'origin_pincode_577002', 'origin_pincode_580020', 'origin_pincode_580023', 'destination_pincode_560001', 'destination_pincode_560002', 'destination_pincode_560038', 'destination_pincode_570001', 'destination_pincode_570004', 'destination_pincode_575001', 'destination_pincode_575003', 'destination_pincode_577001', 'destination_pincode_577002', 'destination_pincode_580020', 'destination_pincode_580023', 'courier_Blue Dart', 'courier_DTDC', 'courier_Delhivery', 'courier_Ecom Express', 'courier_Xpressbees', 'weather_Clear', 'weather_Foggy', 'weather_Rainy', 'traffic_High', 'traffic_Low', 'traffic_Medium']

courier_companies = ["Delhivery", "Blue Dart", "Ecom Express", "Xpressbees", "DTDC"]

def load_model(path='eta_prediction_model.pkl'):
    with open(path, 'rb') as f:
        return pickle.load(f)

def predict_for_case(model, origin, destination, weather, traffic):
    now = datetime.now()
    preds = {}
    for courier in courier_companies:
        input_data = pd.DataFrame(0, index=[0], columns=MODEL_COLUMNS)
        input_data['order_month'] = now.month
        input_data['order_dayofweek'] = now.weekday()
        input_data['order_hour'] = now.hour
        if f'origin_pincode_{origin}' in input_data.columns:
            input_data[f'origin_pincode_{origin}'] = 1
        if f'destination_pincode_{destination}' in input_data.columns:
            input_data[f'destination_pincode_{destination}'] = 1
        if f'weather_{weather}' in input_data.columns:
            input_data[f'weather_{weather}'] = 1
        if f'traffic_{traffic}' in input_data.columns:
            input_data[f'traffic_{traffic}'] = 1
        if f'courier_{courier}' in input_data.columns:
            input_data[f'courier_{courier}'] = 1
        input_data = input_data[MODEL_COLUMNS]
        try:
            val = model.predict(input_data)[0]
        except Exception as e:
            val = None
        preds[courier] = val
    return preds

def print_case(name, preds):
    print('\n==', name)
    for k,v in sorted(preds.items(), key=lambda x: (x[1] is None, x[1])):
        print(f"  {k:12s}: {v}")
    best = min((v,k) for k,v in preds.items() if v is not None)[1]
    print(' -> best:', best)

if __name__ == '__main__':
    model = load_model()
    cases = [
        ('560001','560002','Clear','Low'),
        ('560038','577001','Rainy','High'),
        ('577002','580020','Foggy','Medium'),
        ('575001','575003','Clear','High'),
        ('570001','560038','Rainy','Low'),
    ]
    for c in cases:
        preds = predict_for_case(model, *c)
        print_case(f'orig={c[0]} dest={c[1]} weather={c[2]} traffic={c[3]}', preds)
