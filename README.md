# Smart Courier ETA & Analytics Dashboard

A modern, feature-rich application for predicting courier delivery times, estimating costs, and analyzing delivery performance. This project leverages Machine Learning to recommend the best courier service based on origin, destination, weather, and traffic conditions.

## Key Features

### 1. Intelligent ETA Prediction
-   **Machine Learning Model**: Uses a Random Forest Regressor to predict the Estimated Time of Arrival (ETA) for various courier partners.
-   **Smart Recommendations**: Automatically highlights the courier with the fastest delivery time.
-   **Dynamic Inputs**: Considers real-time factors like:
    -   **Origin & Destination**: Pincode-based routing.
    -   **Weather Conditions**: Impact of Rain, Fog, or Clear skies.
    -   **Traffic Density**: Adjustments for High, Medium, or Low traffic.

### 2. Interactive Map Visualization 
-   **Route Mapping**: Integrated **Folium** maps to visualize the delivery route between the selected Origin and Destination.
-   **Visual Verification**: Markers and poly-lines provide a clear visual confirmation of the shipment path.

### 3. Cost Estimation Engine 
-   **Dynamic Pricing**: Calculates an estimated shipping cost based on:
    -   **Base Rates**: Specific to each courier partner (e.g., Blue Dart, Delhivery).
    -   **Traffic Surcharges**: Additional costs applied during high-traffic periods.
-   **Transparent Metrics**: Displays the estimated cost alongside the ETA for better decision-making.

### 4. Analytics Dashboard 
-   **Performance Insights**: A dedicated tab for analyzing historical delivery data.
-   **Interactive Charts**: Powered by **Plotly**:
    -   **Average ETA by Courier**: Bar charts comparing actual delivery performance.
    -   **Traffic Impact Analysis**: Pie charts showing the distribution of traffic conditions across deliveries.
-   **Data-Driven**: Helps in understanding long-term trends and courier reliability.

### 5. Live Tracking Simulation 
-   **Real-Time Status**: A mock tracking interface to demonstrate shipment monitoring capabilities.
-   **Visual Timeline**: Progress bars and status updates (e.g., "Out for Delivery", "In Transit") to simulate the user experience of tracking a package.

---

## Technology Stack

-   **Frontend**: [Streamlit](https://streamlit.io/) - For building the interactive web interface.
-   **Backend API**: [Flask](https://flask.palletsprojects.com/) - Serves the prediction model via REST API.
-   **Machine Learning**: [Scikit-learn](https://scikit-learn.org/) - For training the ETA prediction model.
-   **Visualization**:
    -   **Folium**: For map rendering.
    -   **Plotly**: For interactive analytics charts.
-   **Data Processing**: [Pandas](https://pandas.pydata.org/) & [NumPy](https://numpy.org/).

---

## Project Structure

```
├── app.py                  # Flask API for serving predictions
├── streamlit_app.py        # Main Streamlit Dashboard application
├── eta_prediction_model.pkl # Trained ML model
├── karnataka_deliveries.csv # Dataset for analytics and training
├── requirements.txt        # Project dependencies
├── scripts/                # Helper scripts (e.g., API key generation)
└── README.md               # Project documentation
```

---

## Quick Start Guide

### Prerequisites
-   Python 3.8 or higher
-   pip (Python package installer)

### Installation (Linux/macOS)

1.  **Clone the repository** (if applicable) or navigate to the project folder.

2.  **Set up a virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

### Running the Application

1.  **Start the Streamlit Dashboard**:
    ```bash
    streamlit run streamlit_app.py
    ```
    The app will open in your browser at `http://localhost:8501`.

2.  **(Optional) Start the Flask API**:
    If you want to use the API mode instead of the local model:
    ```bash
    python app.py
    ```

---

## Usage Instructions

1.  **Prediction Tab**:
    -   Select Origin and Destination pincodes.
    -   Choose current Weather and Traffic conditions.
    -   Click **"Recommend best courier"** to see the fastest courier, estimated cost, and route map.

2.  **Analytics Dashboard**:
    -   Switch to the "Analytics Dashboard" tab to view historical performance metrics and charts.

3.  **Live Tracking**:
    -   Switch to the "Live Tracking" tab and enter a dummy ID to see the tracking simulation.

---

## Future Enhancements
-   **Real-time Geocoding**: Replace mock coordinates with actual API-based geocoding.
-   **Live API Integration**: Connect to real courier APIs for live rates and tracking.
-   **User Authentication**: Add login functionality for personalized dashboards.
