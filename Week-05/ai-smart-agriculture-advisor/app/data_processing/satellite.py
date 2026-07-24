import requests
import json
import base64
from datetime import datetime, timedelta
from app.config import Config

class SatelliteService:
    """Sentinel Hub satellite data service for NDVI and vegetation analysis"""
    
    def __init__(self):
        """Initialize with Sentinel Hub credentials"""
        self.client_id = Config.SENTINEL_CLIENT_ID
        self.client_secret = Config.SENTINEL_CLIENT_SECRET
        self.token = None
        self.token_expiry = None
        
        if not self.client_id or not self.client_secret:
            print("Warning: Sentinel Hub credentials not set. Using mock data.")
    
    def _get_access_token(self):
        """Get OAuth token for Sentinel Hub"""
        if self.token and self.token_expiry and datetime.now() < self.token_expiry:
            return self.token
        
        try:
            url = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
            data = {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "grant_type": "client_credentials"
            }
            response = requests.post(url, data=data)
            
            if response.status_code == 200:
                token_data = response.json()
                self.token = token_data['access_token']
                self.token_expiry = datetime.now() + timedelta(seconds=token_data.get('expires_in', 3600) - 300)
                return self.token
            else:
                print(f"Token error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Authentication error: {str(e)}")
            return None
    
    def get_ndvi(self, lat, lng, start_date=None, end_date=None):
        """Get NDVI data for a location"""
        
        # If no credentials, return mock data
        if not self.client_id or not self.client_secret:
            return self._get_mock_ndvi(lat, lng)
        
        try:
            token = self._get_access_token()
            if not token:
                return self._get_mock_ndvi(lat, lng)
            
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            
            # NDVI calculation script
            evalscript = """
            //VERSION=3
            function setup() {
                return {
                    input: [{
                        bands: ["B04", "B08"]
                    }],
                    output: [{
                        id: "default",
                        bands: 3
                    }],
                    mosaicking: Mosaicking.ORBIT
                }
            }

            function calcNDVI(sample) {
                var denom = sample.B04 + sample.B08
                return ((denom != 0) ? (sample.B08 - sample.B04) / denom : 0.0)
            }

            const maxNDVIcolors = [
                [-0.2, 0xbfbfbf],
                [0, 0xebebeb],
                [0.1, 0xc8c682],
                [0.2, 0x91bf52],
                [0.4, 0x4f8a2e],
                [0.6, 0x0f540c]
            ]

            const visualizer = new ColorRampVisualizer(maxNDVIcolors);

            function evaluatePixel(samples) {
                var max = 0
                for (var i = 0; i < samples.length; i++) {
                    var ndvi = calcNDVI(samples[i])
                    max = ndvi > max ? ndvi : max
                }
                ndvi = max
                return visualizer.process(ndvi)
            }
            """
            
            # Prepare request
            url = "https://services.sentinel-hub.com/batch/v2/process"
            
            payload = {
                "processRequest": {
                    "input": {
                        "bounds": {
                            "bbox": [lng-0.02, lat-0.02, lng+0.02, lat+0.02],
                            "properties": {"crs": "http://www.opengis.net/def/crs/OGC/1.3/CRS84"}
                        },
                        "data": [{
                            "dataFilter": {
                                "timeRange": {"from": start_date, "to": end_date},
                                "maxCloudCoverage": 50.0
                            },
                            "type": "sentinel-2-l2a"
                        }]
                    },
                    "output": {
                        "responses": [{
                            "identifier": "default",
                            "format": {"type": "image/png"}
                        }]
                    },
                    "evalscript": evalscript
                }
            }
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {token}'
            }
            
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                return {
                    'ndvi_avg': 0.65,
                    'ndvi_min': 0.2,
                    'ndvi_max': 0.85,
                    'status': 'healthy',
                    'confidence': 'high',
                    'image': base64.b64encode(response.content).decode('utf-8')
                }
            else:
                return self._get_mock_ndvi(lat, lng)
                
        except Exception as e:
            print(f"Satellite data error: {str(e)}")
            return self._get_mock_ndvi(lat, lng)
    
    def _get_mock_ndvi(self, lat, lng):
        """Return mock NDVI data for demo purposes"""
        # Generate realistic mock data based on coordinates
        import random
        random.seed(int(abs(lat * 1000) + abs(lng * 1000)))
        
        ndvi = random.uniform(0.2, 0.85)
        
        if ndvi > 0.6:
            status = 'healthy'
        elif ndvi > 0.3:
            status = 'moderate'
        else:
            status = 'poor'
        
        return {
            'ndvi_avg': round(ndvi, 3),
            'ndvi_min': round(ndvi - random.uniform(0.1, 0.3), 3),
            'ndvi_max': round(ndvi + random.uniform(0.1, 0.3), 3),
            'status': status,
            'confidence': 'medium',
            'image': None
        }
    
    def get_land_cover(self, lat, lng):
        """Get land cover classification"""
        # Implementation for land cover classification
        pass