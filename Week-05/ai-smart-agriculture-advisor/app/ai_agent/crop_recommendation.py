# app/ai_agent/crop_recommender.py

class CropRecommender:
    """Crop recommendation logic based on soil, climate, region, and season"""
    
    def __init__(self):
        self.crop_database = {
            # ---------- PAKISTAN REGIONS ----------
            'wheat': {
                'soil': ['loamy', 'silt', 'clay'],
                'temp_min': 10,
                'temp_max': 25,
                'water_requirement': 'medium',
                'season': ['winter', 'spring'],
                'growing_days': 90,
                'profit_per_acre': 600,
                'regions': ['punjab', 'sindh', 'kpk', 'balochistan']
            },
            'rice': {
                'soil': ['clay', 'loamy'],
                'temp_min': 20,
                'temp_max': 35,
                'water_requirement': 'high',
                'season': ['summer', 'monsoon'],
                'growing_days': 120,
                'profit_per_acre': 500,
                'regions': ['punjab', 'sindh']
            },
            'cotton': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 20,
                'temp_max': 35,
                'water_requirement': 'medium',
                'season': ['summer', 'spring'],
                'growing_days': 150,
                'profit_per_acre': 750,
                'regions': ['punjab', 'sindh']
            },
            'sugarcane': {
                'soil': ['loamy', 'clay'],
                'temp_min': 22,
                'temp_max': 35,
                'water_requirement': 'high',
                'season': ['summer', 'spring'],
                'growing_days': 365,
                'profit_per_acre': 1000,
                'regions': ['punjab', 'sindh']
            },
            'corn': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 18,
                'temp_max': 32,
                'water_requirement': 'medium',
                'season': ['spring', 'summer'],
                'growing_days': 100,
                'profit_per_acre': 700,
                'regions': ['punjab', 'kpk']
            },
            'soybean': {
                'soil': ['loamy', 'silt'],
                'temp_min': 15,
                'temp_max': 30,
                'water_requirement': 'medium',
                'season': ['spring', 'summer'],
                'growing_days': 85,
                'profit_per_acre': 650,
                'regions': ['punjab']
            },
            'potato': {
                'soil': ['sandy', 'loamy'],
                'temp_min': 10,
                'temp_max': 22,
                'water_requirement': 'medium',
                'season': ['winter', 'spring'],
                'growing_days': 80,
                'profit_per_acre': 800,
                'regions': ['punjab', 'kpk']
            },
            'maize': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 18,
                'temp_max': 32,
                'water_requirement': 'medium',
                'season': ['spring', 'summer'],
                'growing_days': 95,
                'profit_per_acre': 680,
                'regions': ['punjab', 'kpk']
            },
            'barley': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 8,
                'temp_max': 22,
                'water_requirement': 'low',
                'season': ['winter', 'spring'],
                'growing_days': 85,
                'profit_per_acre': 450,
                'regions': ['punjab', 'balochistan', 'kpk']
            },
            'mango': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 25,
                'temp_max': 40,
                'water_requirement': 'medium',
                'season': ['summer', 'spring'],
                'growing_days': 120,
                'profit_per_acre': 1500,
                'regions': ['punjab', 'sindh']
            },
            'dates': {
                'soil': ['sandy', 'loamy'],
                'temp_min': 25,
                'temp_max': 45,
                'water_requirement': 'low',
                'season': ['summer', 'spring'],
                'growing_days': 200,
                'profit_per_acre': 2000,
                'regions': ['sindh', 'balochistan']
            },
            'tobacco': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 18,
                'temp_max': 30,
                'water_requirement': 'medium',
                'season': ['spring', 'summer'],
                'growing_days': 90,
                'profit_per_acre': 900,
                'regions': ['kpk']
            },
            'tomato': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 18,
                'temp_max': 28,
                'water_requirement': 'high',
                'season': ['spring', 'summer'],
                'growing_days': 70,
                'profit_per_acre': 900,
                'regions': ['punjab', 'sindh', 'kpk']
            },
            'onion': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 12,
                'temp_max': 28,
                'water_requirement': 'medium',
                'season': ['winter', 'spring'],
                'growing_days': 90,
                'profit_per_acre': 850,
                'regions': ['punjab', 'sindh', 'kpk']
            },
            'sunflower': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 15,
                'temp_max': 30,
                'water_requirement': 'medium',
                'season': ['spring', 'summer'],
                'growing_days': 80,
                'profit_per_acre': 720,
                'regions': ['punjab', 'sindh']
            },
            'garlic': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 8,
                'temp_max': 22,
                'water_requirement': 'medium',
                'season': ['winter', 'spring'],
                'growing_days': 100,
                'profit_per_acre': 900,
                'regions': ['punjab', 'kpk']
            },
            # ---------- INTERNATIONAL REGIONS ----------
            'dates_medjool': {
                'soil': ['sandy', 'loamy'],
                'temp_min': 25,
                'temp_max': 50,
                'water_requirement': 'low',
                'season': ['summer', 'spring'],
                'growing_days': 180,
                'profit_per_acre': 3000,
                'regions': ['qatar', 'uae', 'saudi']
            },
            'millet': {
                'soil': ['sandy', 'loamy'],
                'temp_min': 20,
                'temp_max': 40,
                'water_requirement': 'low',
                'season': ['summer', 'spring'],
                'growing_days': 70,
                'profit_per_acre': 400,
                'regions': ['qatar', 'uae', 'saudi', 'balochistan']
            },
            'sorghum': {
                'soil': ['sandy', 'loamy'],
                'temp_min': 20,
                'temp_max': 38,
                'water_requirement': 'low',
                'season': ['summer', 'spring'],
                'growing_days': 75,
                'profit_per_acre': 450,
                'regions': ['qatar', 'uae', 'saudi']
            },
            'hydroponic_vegetables': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 18,
                'temp_max': 30,
                'water_requirement': 'medium',
                'season': ['spring', 'summer', 'winter'],
                'growing_days': 45,
                'profit_per_acre': 2000,
                'regions': ['qatar', 'uae', 'saudi']
            },
            'olives': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 10,
                'temp_max': 35,
                'water_requirement': 'low',
                'season': ['spring', 'summer'],
                'growing_days': 180,
                'profit_per_acre': 1200,
                'regions': ['saudi', 'uae']
            },
            'pomegranate': {
                'soil': ['loamy', 'sandy'],
                'temp_min': 15,
                'temp_max': 35,
                'water_requirement': 'medium',
                'season': ['spring', 'summer'],
                'growing_days': 120,
                'profit_per_acre': 1800,
                'regions': ['saudi', 'uae']
            }
        }
        
        # Region Metadata for Response enrichment
        self.region_metadata = {
            'punjab': {
                'name': 'Punjab',
                'climate': 'Subtropical, hot summers (40-45°C), cool winters (5-10°C)',
                'description': 'Agricultural heartland of Pakistan, fertile soil'
            },
            'sindh': {
                'name': 'Sindh',
                'climate': 'Hot and arid (45-50°C in summer), mild winters',
                'description': 'Major producer of cotton, rice, and fruits'
            },
            'kpk': {
                'name': 'Khyber Pakhtunkhwa',
                'climate': 'Temperate, cold winters (0-10°C), moderate summers (25-35°C)',
                'description': 'Known for fruits, vegetables, and tobacco'
            },
            'balochistan': {
                'name': 'Balochistan',
                'climate': 'Arid and semi-arid, extreme temperatures',
                'description': 'Drought-resistant crops and fruit orchards'
            },
            'qatar': {
                'name': 'Qatar',
                'climate': 'Desert climate, very hot summers (45-50°C)',
                'description': 'Focus on water-efficient and high-value crops'
            },
            'uae': {
                'name': 'UAE',
                'climate': 'Desert climate, high temperatures (45-50°C)',
                'description': 'Advanced agriculture with hydroponics'
            },
            'saudi': {
                'name': 'Saudi Arabia',
                'climate': 'Desert and semi-desert, extreme heat',
                'description': 'Growing agricultural sector with modern techniques'
            },
            'general': {
                'name': 'General',
                'climate': 'Variable moderate climate',
                'description': 'General recommendations for moderate climate'
            }
        }

    def get_region_from_location(self, location_string):
        """
        Maps a location string (English, Urdu, or specific cities) to a structured region key.
        """
        if not location_string:
            return "general"
            
        # Standardize string for comparison (lowercase & stripped)
        loc = str(location_string).lower().strip()
        
        # 1. Balochistan Mapping (Handles English, Urdu, Cities and common variants)
        if any(x in loc for x in ['balochistan', 'baluchistan', 'بلوچستان', 'quetta', 'gwadar', 'turbat']):
            return "balochistan"
            
        # 2. Punjab Mapping
        elif any(x in loc for x in ['punjab', 'پنجاب', 'lahore', 'faisalabad', 'multan', 'rawalpindi', 'gujranwala']):
            return "punjab"
            
        # 3. Sindh Mapping
        elif any(x in loc for x in ['sindh', 'سندھ', 'karachi', 'hyderabad', 'sukkur', 'mirpur']):
            return "sindh"
            
        # 4. KPK Mapping
        elif any(x in loc for x in ['kpk', 'khyber', 'pakhtunkhwa', 'خیبر', 'پختونخوا', 'peshawar', 'haripur', 'abbottabad', 'mardan', 'swat', 'nwfp']):
            return "kpk"
            
        # 5. Middle East / Gulf Mapping
        elif any(x in loc for x in ["qatar", "uae", "dubai", "saudi", "arabia", "oman", "kuwait", "قطر", "سعودی", "doha", "abu dhabi", "riyadh", "jeddah"]):
            return "gulf"
            
        # Fallback to general if no match is found
        return "general"
        
    def get_crops_by_region(self, region):
        """Get crops suitable for specific region. If general, return all crops."""
        suitable_crops = []
        for crop, conditions in self.crop_database.items():
            # If the region is 'general', allow all crops to pass through the dynamic filter
            if region == "general" or region in conditions['regions']:
                suitable_crops.append(crop)
            # Support for Gulf Region mapping
            elif region == "gulf" and any(g in conditions['regions'] for g in ['qatar', 'uae', 'saudi']):
                suitable_crops.append(crop)
        return suitable_crops
    
    def recommend_crops(self, soil_type, temperature, water_availability, month, location):
        """Recommend crops based on conditions and location"""
        recommendations = []
        
        # Clean inputs to prevent matching casing issues
        soil_type = str(soil_type).strip().lower()
        water_availability = str(water_availability).strip().lower()
        
        # Detect region and fetch initial crop filter
        region = self.get_region_from_location(location)
        region_crops = self.get_crops_by_region(region)
        
        for crop, conditions in self.crop_database.items():
            if crop not in region_crops:
                continue
                
            score = 0
            reasons = []
            
            # Check soil (30 points)
            if soil_type in conditions['soil']:
                score += 30
                reasons.append(f"✅ Suitable for {soil_type} soil")
            else:
                score += 10
                reasons.append(f"⚠️ {soil_type} soil is not ideal")
            
            # Check temperature (25 points)
            temp = float(temperature) if temperature not in ['N/A', None] else 25
            if conditions['temp_min'] <= temp <= conditions['temp_max']:
                score += 25
                reasons.append(f"✅ Temperature ({temp}°C) is optimal")
            else:
                score += 5
                reasons.append(f"⚠️ Temperature ({temp}°C) is outside ideal range")
            
            # Check water (20 points)
            water_map = {'high': 20, 'medium': 15, 'low': 10, 'rain-fed': 12}
            req_water = water_map.get(conditions['water_requirement'], 0)
            avail_water = water_map.get(water_availability if water_availability else 'medium', 15)
            if avail_water >= req_water:
                score += 20
                reasons.append(f"✅ Water availability ({water_availability}) is sufficient")
            else:
                score += 5
                reasons.append(f"⚠️ Water availability ({water_availability}) may be insufficient")
            
            # Check season (25 points)
            season_map = {1: 'winter', 2: 'winter', 3: 'spring', 4: 'spring',
                          5: 'spring', 6: 'summer', 7: 'summer', 8: 'summer',
                          9: 'monsoon', 10: 'monsoon', 11: 'winter', 12: 'winter'}
            current_season = season_map.get(month, 'spring')
            if current_season in conditions['season']:
                score += 25
                reasons.append(f"✅ Suitable for {current_season} season")
            else:
                score += 5
                reasons.append(f"⚠️ Not ideal for {current_season} season")
            
            # Region bonus (10 points)
            if region in conditions['regions']:
                score += 10
                reasons.append(f"⭐ Highly suitable for {region} region")
            
            if score >= 50:
                recommendations.append({
                    'name': crop.replace('_', ' ').capitalize(),
                    'score': score,
                    'reasons': reasons,
                    'profit': conditions['profit_per_acre'],
                    'days': conditions['growing_days'],
                    'season': ", ".join(conditions['season']).capitalize()
                })
        
        # Sort by score, then by profit margin
        recommendations.sort(key=lambda x: (x['score'], x['profit']), reverse=True)
        return recommendations[:5]