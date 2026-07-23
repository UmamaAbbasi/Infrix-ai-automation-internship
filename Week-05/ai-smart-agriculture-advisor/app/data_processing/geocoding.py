from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

class GeocodingService:
    """OpenStreetMap Nominatim Geocoding Service"""

    def __init__(self):
        self.geolocator = Nominatim(user_agent="ai_smart_agriculture_advisor")

    def geocode_address(self, address):
        """Convert address to latitude and longitude"""
        try:
            location = self.geolocator.geocode(address)

            if location:
                return {
                    "lat": location.latitude,
                    "lng": location.longitude,
                    "formatted_address": location.address,
                    "place_id": None,
                    "address_components": []
                }

            return None

        except GeocoderTimedOut:
            print("Geocoding request timed out.")
            return None

        except Exception as e:
            print(f"Geocoding error: {e}")
            return None

    def reverse_geocode(self, lat, lng):
        """Convert coordinates to address"""
        try:
            location = self.geolocator.reverse((lat, lng))

            if location:
                return {
                    "formatted_address": location.address,
                    "place_id": None
                }

            return None

        except Exception as e:
            print(f"Reverse geocoding error: {e}")
            return None

    def get_elevation(self, lat, lng):
        """
        OpenStreetMap does not provide elevation.
        Returning None.
        """
        return None

    def get_nearby_places(self, lat, lng, radius=5000):
        """
        Nearby agriculture places are not supported by Nominatim.
        Returning empty list.
        """
        return []