# app/ai_agent/gemini_agent.py

import google.generativeai as genai
import json
from app.config import Config
# Line 4 ko is tarah likhein:
from .crop_recommendation import CropRecommender


class GeminiAgent:
    """Google Gemini AI agent - Integrating Advanced Crop Recommendation Logic"""
    
    def __init__(self):
        """Initialize Recommender Engine and Gemini API"""
        self.crop_recommender = CropRecommender()
        
        try:
            if not Config.GOOGLE_GEMINI_API_KEY:
                raise ValueError("GOOGLE_GEMINI_API_KEY is not set in environment")
            
            genai.configure(api_key=Config.GOOGLE_GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-pro')
            self.gemini_available = True
        except Exception as e:
            print(f"⚠️ Gemini not available: {e}")
            self.gemini_available = False
    
    def generate_crop_recommendations(self, data):
        """Generate recommendations using algorithmic matching + LLM advice overlay"""
        
        # 1. Parse input metadata safely with case-insensitive and key-fallback checks
        location = data.get('location', 'general').strip()
        
        # Clean soil type input to lowercase
        soil_type = str(data.get('soil_type', 'loamy')).strip().lower()
        if not soil_type:
            soil_type = 'loamy'
            
        temperature = data.get('temperature', 'N/A')
        
        # Clean water availability
        water_availability = str(data.get('water_availability', 'medium')).strip().lower()
        if not water_availability:
            water_availability = 'medium'
            
        # Ensure month is integer
        try:
            month = int(data.get('month', 3))
        except (ValueError, TypeError):
            month = 3  # March fallback
        
        # 2. Get region metadata info
        region_key = self.crop_recommender.get_region_from_location(location)
        region_meta = self.crop_recommender.region_metadata.get(region_key, self.crop_recommender.region_metadata['general'])
        
        # 3. Calculate mathematically matched crops
        recommended_crops_data = self.crop_recommender.recommend_crops(
            soil_type=soil_type,
            temperature=temperature,
            water_availability=water_availability,
            month=month,
            location=location
        )
        
        # Fallback if no matching crops found at score threshold
        if not recommended_crops_data:
            all_region_names = self.crop_recommender.get_crops_by_region(region_key)
            recommended_crops_data = [
                {
                    'name': name.capitalize(),
                    'score': 50,
                    'reasons': ["General regional fallback choice"],
                    'profit': self.crop_recommender.crop_database[name]['profit_per_acre'],
                    'days': self.crop_recommender.crop_database[name]['growing_days'],
                    'season': "Varies"
                }
                for name in all_region_names
            ]
            recommended_crops_data.sort(key=lambda x: x['profit'], reverse=True)
            recommended_crops_data = recommended_crops_data[:3]

        crop_names = [crop['name'] for crop in recommended_crops_data[:3]]
        avg_profit = sum([crop['profit'] for crop in recommended_crops_data[:3]]) / len(crop_names) if crop_names else 0
        
        # 4. Construct payload template
        response_data = {
            "crops": crop_names,
            "region": region_meta['name'],
            "region_climate": region_meta['climate'],
            "region_description": region_meta['description'],
            "all_region_crops": [c.capitalize() for c in self.crop_recommender.get_crops_by_region(region_key)],
            "yield": f"Expected yield for {region_meta['name']}: 2-4 tons per acre based on matching score.",
            "fertilizer_schedule": "Apply nitrogenous, phosphatic, and potash fertilizers (NPK) according to soil test values.",
            "irrigation_schedule": "Irrigation matches crop needs. Drip systems are highly recommended to save water resources.",
            "disease_prediction": "Watch for local pests. Practice proper crop rotation and integrated pest management (IPM).",
            "harvest_time": "Varies by selected crop (roughly 45-180 days)",
            "estimated_profit": f"Estimated profit: ${avg_profit:.0f} per acre",
            "detailed_recommendations": recommended_crops_data[:3],
            "soil_type": soil_type,
            "water_availability": water_availability,
            "temperature": temperature
        }
        
        # 5. Enrich with Gemini Advice (Without changing selected crops)
        if self.gemini_available:
            try:
                prompt = f"""
                You are a Smart Agriculture Advisor. You must NOT change the crops.
                The crops are selected for {region_meta['name']} using environmental parameters:
                Crops Selected: {', '.join(crop_names)}
                Soil Type: {soil_type}
                Water Availability: {water_availability}
                Temperature: {temperature}°C
                
                Provide brief, highly practical field advice for these crops under these exact conditions.
                Return ONLY valid JSON with these exact keys:
                - additional_advice: "Practical tips for farmers raising these specific crops"
                - climate_tips: "Climate-specific adjustments" 
                - soil_tips: "Soil management tips tailored for {soil_type} soil"
                """
                
                response = self.model.generate_content(prompt)
                response_text = response.text
                
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0]
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0]
                
                try:
                    ai_response = json.loads(response_text)
                    response_data['additional_advice'] = ai_response.get('additional_advice', '')
                    response_data['climate_tips'] = ai_response.get('climate_tips', '')
                    response_data['soil_tips'] = ai_response.get('soil_tips', '')
                except Exception:
                    pass
                    
            except Exception as e:
                print(f"AI formatting error: {e}")
                self._apply_fallback_tips(response_data, crop_names, region_meta, soil_type)
        else:
            self._apply_fallback_tips(response_data, crop_names, region_meta, soil_type)
        
        return json.dumps(response_data, indent=2)

    def _apply_fallback_tips(self, response_data, crop_names, region_meta, soil_type):
        """Standard backup advice strings when Gemini is offline or fails"""
        response_data['additional_advice'] = f"Focus on matching soil moisture levels to {', '.join(crop_names)} rules."
        response_data['climate_tips'] = f"Shield early growth stages against {region_meta['climate']} temperature peaks."
        response_data['soil_tips'] = f"Ensure your {soil_type} soil gets routine structural composting."