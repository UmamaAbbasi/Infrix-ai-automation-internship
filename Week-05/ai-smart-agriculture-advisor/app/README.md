# 🌾 AI Smart Agriculture Advisor

An intelligent, hybrid agricultural decision-support system designed to empower farmers and agronomists with data-driven crop recommendations, weather insights, and localized AI consulting.

---

## 📌 Project Overview

The **AI Smart Agriculture Advisor** combines deterministic algorithmic rule-matching with Generative AI (Google Gemini) to deliver precise, location-aware farming recommendations. Instead of relying solely on LLMs—which can hallucinate—the system enforces a **Hybrid Architecture**:

1. **Rule-Based Engine (`CropRecommender`):** Evaluates soil conditions, seasonal windows, temperature, water availability, and geographical region to generate a score-based list of viable crops.
2. **Generative AI Overlay (`GeminiAgent`):** Acts as an expert agronomist, interpreting algorithmic outputs to generate tailored fertilizer schedules, disease prevention tips, and actionable management strategies.

---

## 🛠️ Tech Stack & Key Tools

| Component | Technology / Tool Used | Purpose |
| :--- | :--- | :--- |
| **Frontend Framework** | Streamlit | Interactive, responsive web UI dashboard |
| **Generative AI** | Google Gemini API (`google-genai`) | Specialized agronomist advisory & dynamic summaries |
| **Geocoding API** | Geopy (`Nominatim`) | Converts location names (English/Urdu) into Lat/Lon coordinates |
| **Weather API** | Open-Meteo API | Fetches real-time climate data (Temperature, Humidity, Rain) |
| **Core Engine** | Custom Python Engine | Deterministic multi-factor scoring algorithm |
| **Data Parsing** | Pydantic / Python JSON | Structured data validation and state management |

---

## 🏗️ Architecture & How It Works

[ User Input ](Location, Soil, Water, Season)│▼[ Geocoding & Weather APIs ] ──► Extracts Lat/Lon & Real-Time Weather Data│▼[ Algorithmic Scoring Engine ] ──► Filters Crops by Region & Calculates Scores (out of 100)│▼[ Google Gemini AI Agent ] ──► Enriches Filtered Results with Actionable Farmer Advice│▼[ Interactive UI Dashboard ] ──► Renders Badges, Charts, Yield/Profit Estimates, & Export Options
### Step-by-Step Flow:
1. **Data Capture:** User enters farm details (Location, Soil Type, Water Level, Month, and optional budget/satellite data).
2. **Location & Weather Fetching:** `Geopy` resolves the location string into geographical coordinates, and `Open-Meteo` fetches live climate metrics.
3. **Region & Multi-Factor Matching:** 
   - `get_region_from_location`: Standardizes English, Urdu, and regional city inputs into structured keys (e.g., `balochistan`, `sindh`, `punjab`, `kpk`, `gulf`).
   - Scoring based on **Soil Compatibility (30 pts)**, **Temperature Range (25 pts)**, **Season Alignment (25 pts)**, **Water Requirement (20 pts)**, and **Region Bonus (10 pts)**.
4. **AI Advisory Enrichment:** Filtered results (score $\ge 50$) are wrapped in a structured prompt and sent to Gemini API for localized agronomic insights.
5. **Dashboard Rendering:** Visual display of top crops, yield expectations, profit calculations, fertilizer schedules, and export features (PDF/JSON).

---

## 🚀 Key Features

* **🌐 Dual Script Localization:** Native support for English and Urdu location inputs (e.g., both *"Balochistan"* and *"بلوچستان"*).
* **🎯 Precision Rule Engine:** Guarantees realistic crop outputs by enforcing hard agronomic boundaries before AI synthesis.
* **🌦️ Live Weather Integration:** Leverages open-access climate APIs to validate crop conditions against actual local weather.
* **📊 Comprehensive Farm Analytics:** Displays estimated yield (tons/acre), profit margins ($/acre), and growth duration.
* **📑 Report Export:** One-click export options to save advisory reports.

---

## 📂 Project Structure

```text
ai-smart-agriculture-advisor/
├── app/
│   ├── main.py                     # Streamlit frontend application
│   ├── ai_agent/
│   │   ├── __init__.py
│   │   ├── gemini_agent.py          # Gemini AI API wrapper & prompt engine
│   │   └── crop_recommender.py      # Core rule-based matching engine
│   └── utils/                      # Helper modules (Weather, Geocoding, PDF)
├── requirements.txt                # Python dependencies
└── README.md                       # Project documentation
⚡ Setup & Installation1. PrerequisitesPython 3.9 or higher installed.Google Gemini API Key.2. Clone repository & Setup EnvironmentBash# Clone the repository
git clone [https://github.com/Umama Abbasi/ai-smart-agriculture-advisor.git]
cd ai-smart-agriculture-advisor

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
3. Environment VariablesCreate a .env file in the project root directory and add your Gemini API key:Code snippetGEMINI_API_KEY=your_google_gemini_api_key_here
4. Run ApplicationBashstreamlit run app/main.py
🧪 Example Test ScenariosScenarioInput LocationSoil TypeWaterSeasonExpected Top CropsArid / Low WaterBalochistan / QuettaSandyLowSummer (July)Dates, Millet, BarleyHigh Moisture / Heavy SoilSindh / KarachiClayHighSummer (July)Rice, SugarcaneFertile HeartlandPunjab / LahoreLoamyMediumWinter (Nov)Wheat, Potato, GarlicTemperate / High AltitudeKPK / SwatLoamyMediumSpring (March)Tobacco, Maize, PotatoDesert / Gulf AgricultureRiyadh / DubaiSandyLow