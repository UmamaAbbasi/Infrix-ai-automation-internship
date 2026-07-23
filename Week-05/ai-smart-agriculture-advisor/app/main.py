import sys
import os

# Add parent directory to Python path so imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import plotly.express as px
import json
import requests
from datetime import datetime
import time

from app.config import Config
from app.data_processing.geocoding import GeocodingService
from app.data_processing.satellite import SatelliteService
from app.data_processing.weather import WeatherService
from app.ai_agent.gemini_agent import GeminiAgent
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
import io

# Page configuration
st.set_page_config(
    page_title="AI Smart Agriculture Advisor",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #555;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #4CAF50;
    }
    .recommendation-box {
        background: #e8f5e9;
        padding: 1.5rem;
        border-radius: 10px;
        border: 2px solid #4CAF50;
        margin: 1rem 0;
    }
    .crop-tag {
        background: #4CAF50;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        display: inline-block;
        margin: 0.2rem;
    }
    .region-badge {
        background: #2196F3;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 10px;
        display: inline-block;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown(
    '<p class="main-header">🌾 AI Smart Agriculture Advisor</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="sub-header">Powered by n8n · Google Gemini · Sentinel Hub · OpenStreetMap</p>',
    unsafe_allow_html=True
)

# Initialize services
@st.cache_resource
def init_services():
    """Initialize all services with caching"""
    try:
        Config.validate()
        return {
            'geocoding': GeocodingService(),
            'satellite': SatelliteService(),
            'weather': WeatherService(),
            'gemini': GeminiAgent()
        }
    except Exception as e:
        st.error(f"⚠️ Configuration Error: {str(e)}")
        st.info("Please set up your .env file with API keys")
        return None

# Initialize session state
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'recommendations' not in st.session_state:
    st.session_state.recommendations = None
if 'farm_data' not in st.session_state:
    st.session_state.farm_data = None

# Sidebar - User Input
with st.sidebar:
    st.header("📍 Farm Details")
    st.markdown("---")
    
    # Input fields
    location = st.text_input(
        "Farm Location (Address)",
        placeholder="e.g., Haripur, KPK, Pakistan",
        help="Enter your farm's full address"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        soil_type = st.selectbox(
            "Soil Type",
            ["Loamy", "Sandy", "Clay", "Silt", "Peaty", "Chalky"],
            help="Soil type affects water retention and nutrient availability"
        )
    with col2:
        water_availability = st.selectbox(
            "Water Availability",
            ["High", "Medium", "Low", "Rain-fed"],
            help="Water source availability for irrigation"
        )
    
    budget = st.number_input(
        "💰 Budget (USD per acre)",
        min_value=50,
        max_value=10000,
        value=500,
        step=50,
        help="Your budget for crop cultivation per acre"
    )
    
    current_month = st.selectbox(
        "📅 Current Month",
        list(range(1, 13)),
        format_func=lambda x: datetime(2024, x, 1).strftime("%B"),
        index=datetime.now().month - 1
    )
    
    # Optional satellite image upload
    st.markdown("---")
    st.subheader("🛰️ Optional")
    uploaded_image = st.file_uploader(
        "Upload Satellite Image (Optional)",
        type=['tif', 'tiff', 'jpg', 'png'],
        help="Upload a satellite image of your farm for advanced analysis"
    )
    
    st.markdown("---")
    analyze_btn = st.button("🔍 Analyze Farm", type="primary", use_container_width=True)
    
    if st.button("🔄 Reset All", use_container_width=True):
        st.session_state.analysis_complete = False
        st.session_state.recommendations = None
        st.session_state.farm_data = None
        st.rerun()

# Main content
if analyze_btn and location:
    services = init_services()
    if not services:
        st.stop()
    
    with st.spinner("🌱 Analyzing your farm data... This may take a few moments."):
        try:
            # Step 1: Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Step 1: Geocode location
            status_text.text("📍 Step 1/5: Converting location to coordinates...")
            geo_data = services['geocoding'].geocode_address(location)
            if not geo_data:
                st.error("❌ Could not find location. Please enter a valid address.")
                st.stop()
            
            lat, lng = geo_data['lat'], geo_data['lng']
            progress_bar.progress(20)
            
            # Step 2: Get weather data
            status_text.text("🌤️ Step 2/5: Fetching weather data...")
            weather_data = services['weather'].get_weather_data(lat, lng)
            if 'error' in weather_data:
                st.warning(f"⚠️ Weather data unavailable: {weather_data['error']}")
                weather_data = {'temperature': 'N/A', 'humidity': 'N/A', 'rainfall': 0}
            progress_bar.progress(40)
            
            # Step 3: Get satellite data
            status_text.text("🛰️ Step 3/5: Analyzing satellite imagery...")
            ndvi_data = services['satellite'].get_ndvi(
                lat, lng,
                start_date="2025-12-01",
                end_date="2026-06-30"
            )
            progress_bar.progress(60)
            
            # Step 4: Prepare data for AI
            # ================== UPDATE THIS PART IN YOUR main.py ==================
            # Step 4: Prepare data for AI
            status_text.text("🧠 Step 4/5: Preparing data for AI analysis...")
            analysis_data = {
                'location': geo_data['formatted_address'],
                'coordinates': {'lat': lat, 'lng': lng},
                'soil_type': soil_type.lower(),                  # <--- Add .lower() here
                'budget': budget,
                'water_availability': water_availability.lower(), # <--- Add .lower() here
                'current_month': int(current_month),             # <--- Force as Integer
                'temperature': weather_data.get('temperature', 'N/A'),
                'rainfall': weather_data.get('rainfall', 'N/A'),
                'ndvi': ndvi_data.get('ndvi_avg', 'N/A'),
                'humidity': weather_data.get('humidity', 'N/A'),
                'ndvi_status': ndvi_data.get('status', 'unknown')
            }
            # ======================================================================
            
            # Step 5: Get region-based recommendations
            status_text.text("🤖 Step 5/5: Generating region-based recommendations...")
            
            # Get recommendations - THIS WILL USE REGION-BASED SYSTEM
            gemini_response = services['gemini'].generate_crop_recommendations(analysis_data)
            
            # Parse AI response
            try:
                recommendations = json.loads(gemini_response)
            except:
                recommendations = {'raw_response': gemini_response}
            
            # Store in session state
            st.session_state.recommendations = recommendations
            st.session_state.farm_data = analysis_data
            st.session_state.analysis_complete = True
            
            progress_bar.progress(100)
            status_text.text("✅ Analysis complete!")
            time.sleep(0.5)
            progress_bar.empty()
            status_text.empty()
            
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")
            st.stop()

# Display Results
if st.session_state.analysis_complete and st.session_state.recommendations:
    data = st.session_state.farm_data
    rec = st.session_state.recommendations
    
    # ========== REGION BADGE ==========
    if 'region' in rec:
        st.markdown(f"""
        <div style="text-align: center; margin-bottom: 20px;">
            <span class="region-badge">📍 Region: {rec['region']}</span>
        </div>
        """, unsafe_allow_html=True)
    
    # Location and Weather Summary
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("📍 Farm Information")
        st.info(f"**Location:** {data['location']}")
        st.metric("Latitude", f"{data['coordinates']['lat']:.6f}")
        st.metric("Longitude", f"{data['coordinates']['lng']:.6f}")
        
        st.subheader("🌡️ Weather Data")
        weather_col1, weather_col2 = st.columns(2)
        weather_col1.metric("Temperature", f"{data['temperature']}°C")
        weather_col2.metric("Humidity", f"{data['humidity']}%")
        st.metric("Rainfall", f"{data['rainfall']} mm")
        
        st.subheader("🛰️ Vegetation Health")
        ndvi_value = data['ndvi']
        ndvi_status = data.get('ndvi_status', 'unknown')
        if ndvi_value != 'N/A' and isinstance(ndvi_value, (int, float)):
            if ndvi_value > 0.6:
                st.success(f"✅ NDVI: {ndvi_value:.2f} (Healthy)")
            elif ndvi_value > 0.3:
                st.warning(f"⚠️ NDVI: {ndvi_value:.2f} (Moderate)")
            else:
                st.error(f"❌ NDVI: {ndvi_value:.2f} (Needs Attention)")
        else:
            st.info("NDVI data not available")
    
    with col2:
        st.subheader("🤖 AI Recommendations")
        
        if isinstance(rec, dict) and 'raw_response' in rec:
            # If raw text response
            st.markdown(rec['raw_response'])
        else:
            # Structured response - SHOW REGION INFO
            if 'region' in rec:
                st.markdown(f"""
                <div class="recommendation-box">
                    <h4>🌍 Region: {rec['region']}</h4>
                    <p><b>Climate:</b> {rec.get('region_climate', 'N/A')}</p>
                    <p><b>Description:</b> {rec.get('region_description', 'N/A')}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Recommended Crops with tags
            if 'crops' in rec:
                st.markdown("### 🌱 Recommended Crops")
                crops_html = ""
                for crop in rec.get('crops', []):
                    crops_html += f'<span class="crop-tag">🌾 {crop}</span> '
                st.markdown(crops_html, unsafe_allow_html=True)
            
            # Detailed recommendations
            if 'detailed_recommendations' in rec:
                with st.expander("📊 Detailed Crop Information"):
                    for crop in rec['detailed_recommendations']:
                        st.markdown(f"""
                        **{crop['name']}**
                        - 💰 Profit: ${crop['profit']}/acre
                        - 📅 Growing Days: {crop['days']} days
                        - 🌤️ Season: {crop['season']}
                        ---
                        """)
            
            if 'yield' in rec:
                st.markdown(f"### 📊 Expected Yield\n{rec['yield']}")
            
            if 'fertilizer_schedule' in rec:
                with st.expander("🧪 Fertilizer Schedule"):
                    st.markdown(rec['fertilizer_schedule'])
            
            if 'irrigation_schedule' in rec:
                with st.expander("💧 Irrigation Schedule"):
                    st.markdown(rec['irrigation_schedule'])
            
            if 'disease_prediction' in rec:
                with st.expander("🦠 Disease Prediction"):
                    st.markdown(rec['disease_prediction'])
            
            if 'harvest_time' in rec:
                st.markdown(f"### 🌾 Harvest Time\n{rec['harvest_time']}")
            
            if 'estimated_profit' in rec:
                st.success(f"### 💰 Estimated Profit\n{rec['estimated_profit']}")
            
            if 'additional_advice' in rec:
                with st.expander("💡 Additional Advice"):
                    st.markdown(rec['additional_advice'])
    
    # Export Options
    st.markdown("---")
    export_col1, export_col2, export_col3 = st.columns(3)
    
    with export_col1:
        if st.button("📊 Export as JSON"):
            json_data = json.dumps({
                'farm_data': data,
                'recommendations': rec
            }, indent=2)
            st.download_button(
                label="📥 Download JSON",
                data=json_data,
                file_name=f"agriculture_report_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
    
    with export_col2:
        if st.button("📋 Copy to Clipboard"):
            st.write("📋 Copy the text below:")
            st.code(json.dumps(rec, indent=2) if isinstance(rec, dict) else rec)
    
    with export_col3:
        # ========== FIXED PDF EXPORT ==========
        def create_pdf_report(data, rec):
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            styles = getSampleStyleSheet()
            
            # Create custom styles
            title_style = ParagraphStyle(
                'TitleStyle',
                parent=styles['Title'],
                fontSize=24,
                alignment=TA_CENTER,
                spaceAfter=30
            )
            
            heading_style = ParagraphStyle(
                'HeadingStyle',
                parent=styles['Heading2'],
                fontSize=16,
                spaceAfter=12
            )
            
            story = []
            
            # Title
            story.append(Paragraph("🌾 AI Smart Agriculture Advisor Report", title_style))
            story.append(Spacer(1, 12))
            
            # Date
            story.append(Paragraph(f"Report Date: {datetime.now().strftime('%B %d, %Y')}", styles["BodyText"]))
            story.append(Spacer(1, 12))
            
            # Region
            if 'region' in rec:
                story.append(Paragraph(f"📍 Region: {rec['region']}", styles["BodyText"]))
                story.append(Paragraph(f"Climate: {rec.get('region_climate', 'N/A')}", styles["BodyText"]))
                story.append(Spacer(1, 12))
            
            # Farm Information
            story.append(Paragraph("<b>Farm Information</b>", heading_style))
            story.append(Paragraph(f"Location: {data['location']}", styles["BodyText"]))
            story.append(Paragraph(f"Soil Type: {data['soil_type']}", styles["BodyText"]))
            story.append(Paragraph(f"Water Availability: {data['water_availability']}", styles["BodyText"]))
            story.append(Paragraph(f"Temperature: {data['temperature']}°C", styles["BodyText"]))
            story.append(Paragraph(f"Humidity: {data['humidity']}%", styles["BodyText"]))
            story.append(Paragraph(f"Rainfall: {data['rainfall']} mm", styles["BodyText"]))
            story.append(Spacer(1, 12))
            
            # Recommended Crops
            story.append(Paragraph("<b>Recommended Crops</b>", heading_style))
            if 'crops' in rec:
                for crop in rec['crops']:
                    story.append(Paragraph(f"• {crop}", styles["BodyText"]))
            story.append(Spacer(1, 12))
            
            # Detailed Crop Information
            if 'detailed_recommendations' in rec:
                story.append(Paragraph("<b>Detailed Crop Information</b>", heading_style))
                for crop in rec['detailed_recommendations']:
                    story.append(Paragraph(f"<b>{crop['name']}</b>", styles["BodyText"]))
                    story.append(Paragraph(f"  Profit: ${crop['profit']}/acre", styles["BodyText"]))
                    story.append(Paragraph(f"  Growing Days: {crop['days']} days", styles["BodyText"]))
                    story.append(Paragraph(f"  Season: {crop['season']}", styles["BodyText"]))
                    story.append(Spacer(1, 6))
            
            # Recommendations
            story.append(Paragraph("<b>Recommendations</b>", heading_style))
            if 'fertilizer_schedule' in rec:
                story.append(Paragraph(f"<b>Fertilizer Schedule:</b> {rec['fertilizer_schedule']}", styles["BodyText"]))
            if 'irrigation_schedule' in rec:
                story.append(Paragraph(f"<b>Irrigation Schedule:</b> {rec['irrigation_schedule']}", styles["BodyText"]))
            if 'disease_prediction' in rec:
                story.append(Paragraph(f"<b>Disease Prediction:</b> {rec['disease_prediction']}", styles["BodyText"]))
            if 'harvest_time' in rec:
                story.append(Paragraph(f"<b>Harvest Time:</b> {rec['harvest_time']}", styles["BodyText"]))
            if 'estimated_profit' in rec:
                story.append(Paragraph(f"<b>Estimated Profit:</b> {rec['estimated_profit']}", styles["BodyText"]))
            if 'additional_advice' in rec:
                story.append(Paragraph(f"<b>Additional Advice:</b> {rec['additional_advice']}", styles["BodyText"]))
            
            # Build PDF
            doc.build(story)
            buffer.seek(0)
            return buffer
        
        if st.button("📥 Download PDF"):
            pdf_buffer = create_pdf_report(data, rec)
            st.download_button(
                label="📥 Download PDF Report",
                data=pdf_buffer,
                file_name=f"Agriculture_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf"
            )

elif analyze_btn and not location:
    st.warning("⚠️ Please enter a farm location address.")

# Info section at bottom
with st.expander("📖 How It Works"):
    st.markdown("""
    ### 🚀 System Workflow
    
    1. **📍 Location Input** - Enter your farm address
    2. **🗺️ Geocoding** - Google Maps converts address to coordinates
    3. **🛰️ Satellite Analysis** - Sentinel Hub analyzes vegetation health (NDVI)
    4. **🌤️ Weather Data** - OpenWeather provides real-time conditions
    5. **🧠 AI Processing** - Google Gemini synthesizes all data
    6. **📊 Recommendations** - Get crops, schedules, and profit estimates
    
    ### 🌍 Region-Specific Crops
    
    - **Punjab**: Wheat, Rice, Cotton, Sugarcane, Corn, Mango
    - **Sindh**: Cotton, Rice, Sugarcane, Mango, Dates
    - **KPK**: Wheat, Maize, Potato, Tobacco, Tomato
    - **Balochistan**: Wheat, Barley, Dates, Millet, Lentil
    - **Qatar/UAE/Saudi**: Dates Medjool, Olives, Pomegranate, Hydroponic Vegetables
    
    ### 🔧 Technologies Used
    
    - **n8n** - Workflow automation
    - **Google Gemini** - AI analysis
    - **Google Maps API** - Geocoding
    - **Sentinel Hub** - Satellite imagery
    - **OpenWeather API** - Weather data
    - **Streamlit** - Frontend UI
    """)