import sys
import os
import streamlit as st

# ensure project root on path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from utils import auth
from backend.inference import predict_user_model
from backend.geolocation import get_location_coordinates
from backend.summarizer import get_precautions, infer_category_from_text
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Smart Waste Management", layout="wide")

# initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

def login_view():
    st.title("🔐 Smart Waste Management")
    st.subheader("Login or Register")
    choice = st.radio("Mode", ["Login", "Register"])
    username = st.text_input("Username", key="auth_user")
    password = st.text_input("Password", type="password", key="auth_pass")
    if st.button("Submit"):
        if choice == "Login":
            success, msg = auth.login_user(username, password)
            if success:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success(msg)
            else:
                st.error(msg)
        else:
            success, msg = auth.register_user(username, password)
            if success:
                st.success(msg)
            else:
                st.error(msg)

def main_view():
    st.sidebar.markdown(f"👋 Welcome, **{st.session_state.username}**")
    action = st.sidebar.selectbox("Action", ["Upload Waste Image", "View Waste Map", "Logout"])

    if action == "Logout":
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.experimental_rerun()

    if action == "Upload Waste Image":
        st.header("🖼 Waste Image Classification")

        uploaded_image = st.file_uploader("Upload waste image", type=["jpg", "jpeg", "png"])

        if uploaded_image:
            if ("uploaded_name" not in st.session_state) or (st.session_state.uploaded_name != uploaded_image.name):
                st.session_state.uploaded_bytes = uploaded_image.read()
                st.session_state.uploaded_name = uploaded_image.name
                # save temp copy for inference
                with open("temp_image.jpg", "wb") as f:
                    f.write(st.session_state.uploaded_bytes)
                # model prediction
                predicted_class, confidence = predict_user_model("temp_image.jpg")
                st.session_state.predicted_class = predicted_class
                st.session_state.confidence = confidence
                # get precautions with heuristics
                st.session_state.precautions = get_precautions(predicted_class, source_hint=st.session_state.uploaded_name)
                # infer better label if raw is vague
                if predicted_class.lower() in ["garbage classification", "unknown", "trash", ""]:
                    inferred = infer_category_from_text(st.session_state.uploaded_name)
                    st.session_state.inferred_label = inferred

        # display image & result
        if "uploaded_bytes" in st.session_state:
            st.subheader("Uploaded Image")
            st.image(st.session_state.uploaded_bytes, use_column_width=True)

            if "predicted_class" in st.session_state:
                display_label = st.session_state.predicted_class
                if "inferred_label" in st.session_state and st.session_state.inferred_label:
                    st.info(f"ℹ️ Model output was vague; heuristic suggests **{st.session_state.inferred_label}**.")
                    display_label = st.session_state.inferred_label
                st.success(f"Prediction: **{display_label}** ({st.session_state.confidence:.2f}%)")
                st.info(f"⚠️ Precautions: {st.session_state.precautions}")

        # location tagging
        st.subheader("📍 Location tagging")
        city = st.text_input("City", value=st.session_state.get("city", ""), placeholder="e.g., Hyderabad")
        area = st.text_input("Area/Locality", value=st.session_state.get("area", ""), placeholder="e.g., Ameerpet")
        st.session_state.city = city
        st.session_state.area = area

        if st.button("Show on Map") or (st.session_state.get("city") and st.session_state.get("area")):
            if not st.session_state.city.strip() or not st.session_state.area.strip():
                st.warning("Enter both city and area.")
            else:
                lat, lon = get_location_coordinates(st.session_state.city, st.session_state.area)
                if lat and lon:
                    st.subheader("Waste Location")
                    m = folium.Map(location=[lat, lon], zoom_start=15)
                    tooltip = st.session_state.get("inferred_label", st.session_state.get("predicted_class", "waste"))
                    folium.Marker([lat, lon], tooltip=f"{tooltip} waste").add_to(m)
                    st_folium(m, width=700)
                else:
                    st.error("Location not found.")

    elif action == "View Waste Map":
        st.header("🗺 Waste Hotspots (future)")
        st.info("This will aggregate tagged waste locations over time.")

if st.session_state.logged_in:
    main_view()
else:
    login_view()
