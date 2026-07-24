import requests
from datetime import datetime, timedelta
from app.config import Config

class WeatherService:
    """OpenWeather API service for weather data"""
    
    def __init__(self):
        """Initialize with OpenWeather API key"""
        self.api_key = Config.OPENWEATHER_API_KEY
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    def get_weather_data(self, lat, lng):
        """Fetch current weather data"""
        if not self.api_key:
            return {'error': 'OPENWEATHER_API_KEY not set'}
        
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lng,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'temperature': data['main']['temp'],
                    'feels_like': data['main']['feels_like'],
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'rainfall': data.get('rain', {}).get('1h', 0),
                    'description': data['weather'][0]['description'],
                    'wind_speed': data['wind']['speed'],
                    'clouds': data['clouds']['all'],
                    'sunrise': datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M'),
                    'sunset': datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M'),
                    'city': data.get('name', 'Unknown')
                }
            else:
                return {'error': f'Weather API error: {response.status_code}'}
                
        except requests.exceptions.Timeout:
            return {'error': 'Weather API timeout'}
        except Exception as e:
            return {'error': f'Weather service error: {str(e)}'}
    
    def get_forecast(self, lat, lng, days=7):
        """Get weather forecast for multiple days"""
        if not self.api_key:
            return {'error': 'OPENWEATHER_API_KEY not set'}
        
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'lat': lat,
                'lon': lng,
                'appid': self.api_key,
                'units': 'metric',
                'cnt': days * 8  # 8 readings per day (3-hour intervals)
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                forecasts = []
                
                for item in data['list']:
                    forecast = {
                        'datetime': item['dt_txt'],
                        'temperature': item['main']['temp'],
                        'humidity': item['main']['humidity'],
                        'rainfall': item.get('rain', {}).get('3h', 0),
                        'description': item['weather'][0]['description'],
                        'wind_speed': item['wind']['speed']
                    }
                    forecasts.append(forecast)
                
                return {
                    'city': data['city']['name'],
                    'country': data['city']['country'],
                    'forecasts': forecasts
                }
            else:
                return {'error': f'Forecast API error: {response.status_code}'}
                
        except Exception as e:
            return {'error': f'Forecast service error: {str(e)}'}
    
    def get_agricultural_weather(self, lat, lng):
        """Get weather data specifically for agriculture"""
        weather = self.get_weather_data(lat, lng)
        if 'error' in weather:
            return weather
        
        # Add agricultural metrics
        agri_weather = {
            **weather,
            'growing_degree_days': self._calculate_gdd(weather['temperature']),
            'evapotranspiration': self._calculate_et(weather['temperature'], weather['humidity'], weather['wind_speed']),
            'frost_risk': weather['temperature'] < 2,
            'heat_stress': weather['temperature'] > 35
        }
        return agri_weather
    
    def _calculate_gdd(self, temp):
        """Calculate Growing Degree Days"""
        base_temp = 10  # Base temperature for most crops
        return max(0, temp - base_temp)
    
    def _calculate_et(self, temp, humidity, wind_speed):
        """Simple evapotranspiration calculation"""
        # Simplified Penman-Monteith approximation
        et = (0.0023 * (temp + 17.8) * (temp**0.5) * (1 - humidity/100))
        return round(max(0, et * wind_speed * 0.1), 2)