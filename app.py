from flask import Flask, request, jsonify
import pickle
import pandas as pd
from datetime import datetime
import os
import json

# Initialize Flask app
app = Flask(__name__)

# Load the trained model and define lists
try:
    model = pickle.load(open('eta_prediction_model.pkl', 'rb'))
except FileNotFoundError:
    # This will be handled by the Flask app's error handling if the file is not found at runtime
    pass


# Simple file-backed API key storage for demo purposes.
API_KEYS_FILE = os.path.join(os.path.dirname(__file__), 'api_keys.json')
def load_api_keys():
    try:
        with open(API_KEYS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # expect format {"key": {"owner": "...", ...}}
            return set(data.keys())
    except Exception:
        return set()

API_KEYS = load_api_keys()

# Define the lists used during training
courier_companies = ["Delhivery", "Blue Dart", "Ecom Express", "Xpressbees", "DTDC"]
model_columns = ['order_month', 'order_dayofweek', 'order_hour', 'origin_pincode_560001', 'origin_pincode_560002', 'origin_pincode_560038', 'origin_pincode_570001', 'origin_pincode_570004', 'origin_pincode_575001', 'origin_pincode_575003', 'origin_pincode_577001', 'origin_pincode_577002', 'origin_pincode_580020', 'origin_pincode_580023', 'destination_pincode_560001', 'destination_pincode_560002', 'destination_pincode_560038', 'destination_pincode_570001', 'destination_pincode_570004', 'destination_pincode_575001', 'destination_pincode_575003', 'destination_pincode_577001', 'destination_pincode_577002', 'destination_pincode_580020', 'destination_pincode_580023', 'courier_Blue Dart', 'courier_DTDC', 'courier_Delhivery', 'courier_Ecom Express', 'courier_Xpressbees', 'weather_Clear', 'weather_Foggy', 'weather_Rainy', 'traffic_High', 'traffic_Low', 'traffic_Medium']

@app.route('/recommend-courier', methods=['POST'])
def recommend_courier():
    # Retrieve JSON data and perform error handling
    # Simple API key check (header: X-API-Key)
    api_key = request.headers.get('X-API-Key')
    if not api_key or api_key not in API_KEYS:
        return jsonify({"error": "Unauthorized", "message": "Missing or invalid API key. Use scripts/create_api_key.py to create one for demo."}), 401

    data = request.get_json()
    required_fields = ['origin_pincode', 'destination_pincode', 'weather', 'traffic']

    if not data:
        return jsonify({"error": "Invalid input", "message": "Request body must be a valid JSON."}), 400

    for field in required_fields:
        if field not in data:
            return jsonify({"error": "Invalid input", "message": f"'{field}' is a required field."}), 400

    origin = data['origin_pincode']
    destination = data['destination_pincode']
    weather = data['weather']
    traffic = data['traffic']

    predictions = {}
    now = datetime.now()

    # Loop through each courier to get a prediction
    for courier in courier_companies:
        # Construct the input DataFrame for the model
        input_data = pd.DataFrame(0, index=[0], columns=model_columns)

        # Populate time-based features
        input_data['order_month'] = now.month
        input_data['order_dayofweek'] = now.weekday()
        input_data['order_hour'] = now.hour

        # Set one-hot encoded features based on user input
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

        # Ensure all columns are in the correct order
        input_data = input_data[model_columns]

        # Make a prediction
        predicted_eta = model.predict(input_data)[0]
        predictions[courier] = round(predicted_eta, 2)

    # Determine the best courier
    best_courier = min(predictions, key=predictions.get)

    # Send JSON response
    response = {
        "recommended_courier": best_courier,
        "etas": predictions
    }

    return jsonify(response)

if __name__ == '__main__':
    # Note: In a production environment, use a WSGI server like Gunicorn
    app.run(debug=True)
