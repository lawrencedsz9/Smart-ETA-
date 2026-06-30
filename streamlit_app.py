import streamlit as st
import streamlit.components.v1 as components
import pickle
import pandas as pd
from datetime import datetime
import json
import random
import requests
import folium
from streamlit_folium import st_folium
import plotly.express as px
import plotly.graph_objects as go


st.set_page_config(page_title="Courier ETA Recommender", layout="wide")


def load_model(path='eta_prediction_model.pkl'):
    try:
        with open(path, 'rb') as f:
            return pickle.load(f)
    except FileNotFoundError:
        return None


model = load_model()

# Core lists (kept in sync with Flask app)
courier_companies = ["Delhivery", "Blue Dart", "Ecom Express", "Xpressbees", "DTDC"]
model_columns = ['order_month', 'order_dayofweek', 'order_hour', 'origin_pincode_560001', 'origin_pincode_560002', 'origin_pincode_560038', 'origin_pincode_570001', 'origin_pincode_570004', 'origin_pincode_575001', 'origin_pincode_575003', 'origin_pincode_577001', 'origin_pincode_577002', 'origin_pincode_580020', 'origin_pincode_580023', 'destination_pincode_560001', 'destination_pincode_560002', 'destination_pincode_560038', 'destination_pincode_570001', 'destination_pincode_570004', 'destination_pincode_575001', 'destination_pincode_575003', 'destination_pincode_577001', 'destination_pincode_577002', 'destination_pincode_580020', 'destination_pincode_580023', 'courier_Blue Dart', 'courier_DTDC', 'courier_Delhivery', 'courier_Ecom Express', 'courier_Xpressbees', 'weather_Clear', 'weather_Foggy', 'weather_Rainy', 'traffic_High', 'traffic_Low', 'traffic_Medium']


def render_hero():
    # Lottie animation (delivery truck) + title with blurred gradient background for a realistic UI feel
    hero_html = '''
    <div style="display:flex;align-items:center;gap:30px;padding:18px 24px;background:linear-gradient(135deg,#0f172a,#0b1220);border-radius:12px;color:#fff;margin-bottom:18px;">
      <div style="flex:0 0 220px;">
        <div id="lottie" style="width:220px;height:220px;margin:0 auto"></div>
      </div>
      <div style="flex:1;">
        <h1 style="font-family: Inter, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; font-size:34px;margin:0 0 6px 0;color:#fff;">Courier ETA Recommender</h1>
        <p style="margin:0;color:#cbd5e1;font-size:16px;line-height:1.4">Choose origin, destination, weather and traffic. The app predicts courier ETAs and animates results so you can present a smooth demo.</p>
      </div>
    </div>

    <script src="https://unpkg.com/lottie-web@5.10.1/build/player/lottie.min.js"></script>
    <script>
    const anim = lottie.loadAnimation({
      container: document.getElementById('lottie'),
      renderer: 'svg',
      loop: true,
      autoplay: true,
      path: 'https://assets2.lottiefiles.com/packages/lf20_zkxw8d.json' // delivery truck animation
    });
    </script>
    '''
    components.html(hero_html, height=260)


# Load sample data pincodes for nicer UI (falls back to defaults)
try:
    samples_df = pd.read_csv('karnataka_deliveries.csv')
    pincodes = sorted({str(x) for x in samples_df['origin_pincode'].dropna().astype(str).unique()} | {str(x) for x in samples_df['destination_pincode'].dropna().astype(str).unique()})
except Exception:
    pincodes = ['560001','560002','560038','570001','570004','575001','575003','577001','577002','580020','580023']


def render_results_animation(predictions):
    # predictions: dict courier->eta number
    # Build animated cards using CSS + JS; lower ETA = shorter bar
    payload = json.dumps(predictions)
    html_template = '''
    <style>
    .card-wrap {display:flex;flex-direction:column;gap:12px;padding:12px}
    .courier-card {display:flex;align-items:center;gap:12px;padding:12px;border-radius:10px;background:linear-gradient(90deg,#ffffff,#f8fafc);box-shadow:0 6px 18px rgba(2,6,23,0.08);}
    .logo {width:64px;height:64px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-weight:700;color:#0b1220;background:linear-gradient(135deg,#e2e8f0,#c7d2fe)}
    .meta {flex:1}
    .bar-bg {height:14px;background:#e6eef8;border-radius:12px;overflow:hidden;margin-top:6px}
    .bar-fill {height:100%;width:0;background:linear-gradient(90deg,#06b6d4,#0ea5a5);transition:width 1.6s cubic-bezier(.2,.9,.2,1);}
    .eta {font-weight:600;color:#0f172a}
    .best {box-shadow:0 10px 30px rgba(14,165,233,0.14);border:1px solid rgba(14,165,233,0.12)}
    </style>

    <div class="card-wrap" id="cards">
    </div>

    <script>
    const data = __PREDICTIONS__;
    const keys = Object.keys(data);
    // compute normalization to translate ETA -> width (smaller ETA -> larger width)
    const vals = keys.map(k=>data[k]);
    const max = Math.max(...vals);
    const min = Math.min(...vals);
    const range = Math.max(1, max-min);

    function makeCard(name,val,idx){
      const div = document.createElement('div');
      div.className = 'courier-card';
      const logo = document.createElement('div'); logo.className='logo'; logo.innerText = name.split(' ')[0];
      const meta = document.createElement('div'); meta.className='meta';
      const title = document.createElement('div'); title.innerText = name; title.style.fontWeight = '700'; title.style.color='#0f172a';
      const eta = document.createElement('div'); eta.className='eta'; eta.innerText = val + ' (lower is better)';
      const barbg = document.createElement('div'); barbg.className='bar-bg';
      const bar = document.createElement('div'); bar.className='bar-fill';
      barbg.appendChild(bar);
      meta.appendChild(title); meta.appendChild(eta); meta.appendChild(barbg);
      div.appendChild(logo); div.appendChild(meta);
      return {el:div,bar:bar};
    }

    const container = document.getElementById('cards');
    const cards = [];
    keys.forEach((k,i)=>{
      const card = makeCard(k,data[k],i);
      container.appendChild(card.el);
      cards.push({name:k,val:data[k],bar:card.bar});
    });

    // animate after small delay so presenter sees build-up
    setTimeout(()=>{
      // sort by ETA ascending and highlight best
      cards.sort((a,b)=>a.val-b.val);
      cards.forEach((c,idx)=>{
        // normalized: lower ETA -> higher width
        const normalized = (max - c.val) / (range);
        const pct = 20 + Math.round(normalized * 76); // between 20% and 96%
        c.bar.style.width = pct + '%';
        if(idx===0){
          c.bar.parentElement.parentElement.classList.add('best');
        }
      });
    }, 320);
    </script>
    '''
    html = html_template.replace('__PREDICTIONS__', payload)
    components.html(html, height=420)


def main():
  render_hero()

  # layout: left sidebar for inputs, right for real-time preview
  with st.sidebar.form('input_form'):
    st.subheader('Prediction inputs')
    demo_mode = st.checkbox('Demo mode (use sample data)', value=False)

    origin = st.selectbox('Origin pincode', options=pincodes, index=0)
    destination = st.selectbox('Destination pincode', options=pincodes, index=1)
    weather = st.selectbox('Weather', ['Clear', 'Foggy', 'Rainy'])
    traffic = st.selectbox('Traffic', ['Low', 'Medium', 'High'])
    use_api = st.checkbox('Use Flask API (localhost)', value=False)
    api_key = st.text_input('API key for Flask API', value='', type='password')

    col1, col2 = st.columns([1,1])
    with col1:
      submitted = st.form_submit_button('Recommend best courier')
    with col2:
      if st.form_submit_button('Random sample'):
        # pick a random row and update using session state
        try:
          row = samples_df.sample(1).iloc[0]
          st.session_state['origin'] = str(row['origin_pincode'])
          st.session_state['destination'] = str(row['destination_pincode'])
          st.session_state['weather'] = row['weather'] if pd.notna(row['weather']) else 'Clear'
          st.session_state['traffic'] = row['traffic'] if pd.notna(row['traffic']) else 'Low'
        except Exception:
          pass

  # support session_state populated by Random sample
  origin = st.session_state.get('origin', origin)
  destination = st.session_state.get('destination', destination)
  weather = st.session_state.get('weather', weather)
  traffic = st.session_state.get('traffic', traffic)

  # Create Tabs
  tab1, tab2, tab3 = st.tabs(["🚚 Prediction & Map", "📊 Analytics Dashboard", "📦 Live Tracking"])

  with tab1:
      st.markdown("### 📍 Route & ETA Prediction")
      
      # Map Visualization (Mock coordinates for demo)
      # In a real app, we would geocode these pincodes
      coords = {
          '560001': [12.9716, 77.5946], '560002': [12.9600, 77.5750], 
          '560038': [12.9800, 77.6400], '570001': [12.2958, 76.6394],
          '570004': [12.3200, 76.6600], '575001': [12.9141, 74.8560],
          '575003': [12.8900, 74.8400], '577001': [13.9299, 75.5681],
          '577002': [13.9500, 75.5800], '580020': [15.3647, 75.1240],
          '580023': [15.3800, 75.1400]
      }
      
      col_map, col_pred = st.columns([1, 1])
      
      with col_map:
          if origin in coords and destination in coords:
              m = folium.Map(location=[13.5, 76.0], zoom_start=6)
              folium.Marker(coords[origin], popup=f"Origin: {origin}", icon=folium.Icon(color="green")).add_to(m)
              folium.Marker(coords[destination], popup=f"Destination: {destination}", icon=folium.Icon(color="red")).add_to(m)
              folium.PolyLine([coords[origin], coords[destination]], color="blue", weight=2.5, opacity=1).add_to(m)
              st_folium(m, width=400, height=300)
          else:
              st.info("Map visualization available for standard pincodes.")

      with col_pred:


        if model is None and not use_api:
          st.error("Model file 'eta_prediction_model.pkl' not found. Place it in the project folder to enable predictions.")
          st.info('You can still use this UI as a visual demo; predictions will appear once the model file is present or if you use the Flask API.')
          # continue; allow API-only flow

        if submitted:
          # Attempt to call Flask API first when requested; otherwise fall back to local model
          filtered = {}
          if use_api:
            try:
              payload = {
                "origin_pincode": origin,
                "destination_pincode": destination,
                "weather": weather,
                "traffic": traffic,
              }
              headers = {}
              if api_key:
                headers['X-API-Key'] = api_key
              resp = requests.post('http://127.0.0.1:5000/recommend-courier', json=payload, headers=headers, timeout=6)
              if resp.status_code == 200:
                resp_json = resp.json()
                filtered = resp_json.get('etas', {}) or {}
              else:
                st.error(f"API error {resp.status_code}: {resp.text}")
                filtered = {}
            except requests.exceptions.RequestException as e:
              st.warning(f"Failed to reach Flask API: {e}. Falling back to local model.")
              filtered = {}

          # Fallback to local model if API not used or failed
          if not use_api or not filtered:
            if model is None:
              if not filtered:
                st.error("Model file not loaded and API not available.")
                filtered = {}
            else:
              now = datetime.now()
              predictions = {}
              for courier in courier_companies:
                input_data = pd.DataFrame(0, index=[0], columns=model_columns)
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

                input_data = input_data[model_columns]
                try:
                  predicted_eta = model.predict(input_data)[0]
                  predictions[courier] = round(predicted_eta, 2)
                except Exception:
                  predictions[courier] = None

              # remove couriers that failed
              filtered = {k: v for k, v in predictions.items() if v is not None}

          if not filtered:
            st.error('No valid predictions were produced. Check the model and input features or the API.')
          else:
            # show animated results block
            render_results_animation(filtered)
            best = min(filtered, key=filtered.get)
            
            # Cost Estimation Logic
            base_cost = 50
            cost_multiplier = {'Delhivery': 1.2, 'Blue Dart': 1.5, 'DTDC': 1.1, 'Xpressbees': 1.0, 'Ecom Express': 0.9}
            est_cost = base_cost * cost_multiplier.get(best, 1.0) * (1 + (0.1 if traffic == 'High' else 0))
            
            st.success(f"### Recommended: **{best}**")
            st.metric("Estimated ETA", f"{filtered[best]} hours")
            st.metric("Estimated Cost", f"₹{int(est_cost)}")
      # show confetti celebration for presentation (runs client-side)
      confetti_html = '''
      <canvas id="confetti" style="position:fixed;pointer-events:none;top:0;left:0;right:0;bottom:0;z-index:9999;"></canvas>
      <script>
      // simple confetti using canvas
      (function(){
        var end = Date.now() + 1500;
        var colors = ['#bb0000','#ffffff','#ffaa00','#00bbff','#22c55e'];
        function randomInt(min,max){return Math.floor(Math.random()*(max-min+1))+min}
        var canvas = document.getElementById('confetti');
        var ctx = canvas.getContext('2d');
        function resize(){canvas.width = window.innerWidth; canvas.height = window.innerHeight}
        window.addEventListener('resize', resize);
        resize();
        var particles = [];
        for(var i=0;i<80;i++){
        particles.push({x:Math.random()*canvas.width,y:Math.random()*-canvas.height, r:randomInt(4,9), c:colors[randomInt(0,colors.length-1)], vx:(Math.random()-0.5)*6, vy:Math.random()*6+2, rot:Math.random()*360});
        }
        function draw(){
        ctx.clearRect(0,0,canvas.width,canvas.height);
        particles.forEach(function(p){
          p.x += p.vx; p.y += p.vy; p.vy *= 1.001; p.rot += 6;
          ctx.save(); ctx.translate(p.x,p.y); ctx.rotate(p.rot*Math.PI/180);
          ctx.fillStyle = p.c; ctx.fillRect(-p.r/2,-p.r/2,p.r,p.r);
          ctx.restore();
        });
        }
        (function anim(){ draw(); if(Date.now() < end) requestAnimationFrame(anim); else canvas.remove();})();
      })();
      </script>
      '''
      components.html(confetti_html, height=0)

  with tab2:
      st.markdown("### 📊 Historical Analytics")
      try:
          df = pd.read_csv('karnataka_deliveries.csv')
          
          # 1. Avg ETA by Courier
          if 'courier' in df.columns and 'delivery_date' in df.columns and 'order_date' in df.columns:
              df['delivery_date'] = pd.to_datetime(df['delivery_date'])
              df['order_date'] = pd.to_datetime(df['order_date'])
              df['actual_eta'] = (df['delivery_date'] - df['order_date']).dt.total_seconds() / 86400
              
              avg_eta = df.groupby('courier')['actual_eta'].mean().reset_index()
              fig_bar = px.bar(avg_eta, x='courier', y='actual_eta', title="Average Actual ETA (Days)", color='courier')
              st.plotly_chart(fig_bar, use_container_width=True)
          
          # 2. Traffic Distribution
          if 'traffic' in df.columns:
              traffic_counts = df['traffic'].value_counts().reset_index()
              traffic_counts.columns = ['traffic', 'count']
              fig_pie = px.pie(traffic_counts, values='count', names='traffic', title="Traffic Condition Distribution")
              st.plotly_chart(fig_pie, use_container_width=True)

      except Exception as e:
          st.error(f"Could not load analytics: {e}")

  with tab3:
      st.markdown("### 📦 Live Package Tracking")
      track_id = st.text_input("Enter Tracking ID (Demo: try any number)")
      if track_id:
          st.info(f"Tracking status for ID: {track_id}")
          st.markdown("""
          *   **09:00 AM**: Out for Delivery 🚚
          *   **06:30 AM**: Arrived at Hub 🏢
          *   **Yesterday**: In Transit ✈️
          """)
          st.progress(75)


if __name__ == '__main__':
    main()

