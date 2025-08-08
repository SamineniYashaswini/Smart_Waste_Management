from geopy.geocoders import Nominatim

def get_location_coordinates(city, area):
    geolocator = Nominatim(user_agent="smart_waste_app")
    location = geolocator.geocode(f"{area}, {city}")
    if location:
        return location.latitude, location.longitude
    return None, None
