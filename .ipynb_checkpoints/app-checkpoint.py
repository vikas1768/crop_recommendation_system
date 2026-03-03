import streamlit as st
import pandas as pd
import pickle
from datetime import datetime

# ==============================
# Load ML Models
# ==============================
encoder = pickle.load(open("models/encoder.pkl", 'rb'))
scaler = pickle.load(open("models/scaler.pkl", 'rb'))
model_gbc = pickle.load(open("models/model_gbc.pkl", 'rb'))

# ==============================
# Prediction Function
# ==============================
def predict_crop(N, P, K, temperature, humidity, ph, rainfall):
    input_df = pd.DataFrame([[N, P, K, temperature, humidity, ph, rainfall]],
                            columns=['N','P','K','temperature','humidity','ph','rainfall'])
    scaled = scaler.transform(input_df)
    pred = model_gbc.predict(scaled)
    return encoder.inverse_transform(pred)[0]

# ==============================
# Fertilizer Quantity Calculator
# ==============================
def fertilizer_quantity(N, P, K):
    fert = {}
    if N < 50:
        fert["Urea"] = "40–60 kg/acre"
    if P < 30:
        fert["SSP"] = "50 kg/acre"
    if K < 40:
        fert["MOP"] = "20–30 kg/acre"
    if not fert:
        fert["Balanced"] = "No major fertilizer required"
    return fert

# ==============================
# Season Detection (India)
# ==============================
def get_season():
    month = datetime.now().month
    if month in [6,7,8,9]:
        return "Kharif"
    elif month in [10,11,12,1]:
        return "Rabi"
    else:
        return "Zaid"

# ==============================
# Risk Alerts
# ==============================
def risk_alert(rainfall, humidity, temperature):
    alerts = []
    if rainfall > 250:
        alerts.append("⚠️ Flood risk — ensure drainage.")
    if rainfall < 40:
        alerts.append("⚠️ Drought risk — plan irrigation.")
    if humidity > 85:
        alerts.append("⚠️ High disease risk (fungal infections).")
    if temperature > 38:
        alerts.append("⚠️ Heat stress risk.")
    return alerts

# ==============================
# Streamlit UI
# ==============================
st.set_page_config(page_title="Smart Farming Advisor", page_icon="🌾", layout="wide")

st.title("🌾  Smart Farming Advisor")
st.caption("AI-powered crop & fertilizer recommendations for Indian farmers")

st.divider()

# Inputs
st.subheader("📥 Farm Details")

col1, col2 = st.columns(2)

with col1:
    soil_type = st.selectbox("Soil Type", ["Loamy", "Clay", "Sandy", "Black", "Red"])
    N = st.number_input("Nitrogen (N)", 0.0, 200.0, 50.0)
    P = st.number_input("Phosphorus (P)", 0.0, 200.0, 40.0)
    K = st.number_input("Potassium (K)", 0.0, 200.0, 40.0)
    ph = st.number_input("Soil pH", 0.0, 14.0, 6.5)

with col2:
    district = st.text_input("District", "Ghaziabad")
    temperature = st.number_input("Temperature (°C)", -5.0, 50.0, 25.0)
    humidity = st.number_input("Humidity (%)", 0.0, 100.0, 70.0)
    rainfall = st.number_input("Rainfall (mm)", 0.0, 500.0, 100.0)

season = get_season()
st.info(f"🌤 Current Season in India: **{season}**")

st.divider()

# Prediction
if st.button("🌱 Get Recommendations", use_container_width=True):

    crop = predict_crop(N, P, K, temperature, humidity, ph, rainfall)

    st.success(f"✅ Recommended Crop for {district}: **{crop}**")

    # Fertilizer Advice
    st.subheader("🧪 Fertilizer Recommendation (per acre)")
    fert = fertilizer_quantity(N, P, K)
    for f, qty in fert.items():
        st.write(f"✔️ {f}: {qty}")

    # Soil Health
    st.subheader("🌍 Soil Health")
    if ph < 5.5:
        st.warning("Soil is acidic — add lime.")
    elif ph > 7.5:
        st.warning("Soil is alkaline — add gypsum/organic compost.")
    else:
        st.success("Soil pH is optimal.")

    # Risk Alerts
    st.subheader("⚠️ Risk Alerts")
    alerts = risk_alert(rainfall, humidity, temperature)
    if alerts:
        for alert in alerts:
            st.error(alert)
    else:
        st.success("No major risks detected.")

    # Seasonal Advice
    st.subheader("📅 Seasonal Advice")
    if season == "Kharif":
        st.write("Best crops: Rice, Maize, Cotton, Soybean")
    elif season == "Rabi":
        st.write("Best crops: Wheat, Mustard, Barley, Gram")
    else:
        st.write("Best crops: Watermelon, Cucumber, Fodder crops")

    st.divider()
    st.caption("🌱 Smart farming improves yield, reduces cost, and protects soil health.")
