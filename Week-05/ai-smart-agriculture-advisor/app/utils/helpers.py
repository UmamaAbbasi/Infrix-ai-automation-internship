import json
import pandas as pd
from datetime import datetime
import re

def format_recommendations(recommendations):
    """Format recommendations for display"""
    if isinstance(recommendations, dict):
        if 'raw_response' in recommendations:
            return recommendations['raw_response']
        
        formatted = []
        for key, value in recommendations.items():
            if key == 'crops':
                formatted.append(f"### 🌱 Recommended Crops")
                for crop in value:
                    formatted.append(f"- {crop}")
            elif key == 'yield':
                formatted.append(f"\n### 📊 Expected Yield\n{value}")
            elif key == 'fertilizer_schedule':
                formatted.append(f"\n### 🧪 Fertilizer Schedule\n{value}")
            elif key == 'irrigation_schedule':
                formatted.append(f"\n### 💧 Irrigation Schedule\n{value}")
            elif key == 'disease_prediction':
                formatted.append(f"\n### 🦠 Disease Prediction\n{value}")
            elif key == 'harvest_time':
                formatted.append(f"\n### 🌾 Harvest Time\n{value}")
            elif key == 'estimated_profit':
                formatted.append(f"\n### 💰 Estimated Profit\n{value}")
        
        return '\n'.join(formatted)
    return str(recommendations)

def create_timeline(data):
    """Create a timeline of events"""
    if not data:
        return []
    
    timeline = []
    
    # Add events in sequence
    timeline.append({
        'step': 1,
        'action': 'Location Geocoded',
        'status': 'completed',
        'timestamp': datetime.now().strftime('%H:%M:%S')
    })
    
    timeline.append({
        'step': 2,
        'action': 'Weather Data Fetched',
        'status': 'completed',
        'timestamp': datetime.now().strftime('%H:%M:%S')
    })
    
    timeline.append({
        'step': 3,
        'action': 'Satellite Data Analyzed',
        'status': 'completed',
        'timestamp': datetime.now().strftime('%H:%M:%S')
    })
    
    timeline.append({
        'step': 4,
        'action': 'AI Analysis Complete',
        'status': 'completed',
        'timestamp': datetime.now().strftime('%H:%M:%S')
    })
    
    return timeline

def validate_coordinates(lat, lng):
    """Validate latitude and longitude"""
    try:
        lat = float(lat)
        lng = float(lng)
        return -90 <= lat <= 90 and -180 <= lng <= 180
    except:
        return False

def clean_text(text):
    """Clean text for display"""
    if not text:
        return ''
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def parse_budget(budget_str):
    """Parse budget from string to number"""
    if isinstance(budget_str, (int, float)):
        return budget_str
    
    # Remove currency symbols and commas
    cleaned = re.sub(r'[$,]', '', str(budget_str))
    try:
        return float(cleaned)
    except:
        return 0

def get_season(month):
    """Get season based on month"""
    seasons = {
        'winter': [12, 1, 2],
        'spring': [3, 4, 5],
        'summer': [6, 7, 8],
        'fall': [9, 10, 11]
    }
    
    for season, months in seasons.items():
        if month in months:
            return season
    return 'spring'

def format_currency(amount):
    """Format currency"""
    if amount >= 1000:
        return f"${amount:,.0f}"
    return f"${amount:.2f}"

def read_json_file(filepath):
    """Read JSON file safely"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_json_file(data, filepath):
    """Save data as JSON file"""
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except:
        return False

def generate_report_id():
    """Generate unique report ID"""
    return f"AGRI-{datetime.now().strftime('%Y%m%d')}-{datetime.now().strftime('%H%M%S')}"