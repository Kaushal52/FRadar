import requests
import folium
import webbrowser
from dotenv import load_dotenv
import os
from datetime import datetime
import pytz

# Load environment variables
load_dotenv()
API_KEY = os.getenv("API_KEY", "e4f58a8573f78b1ae1453b9391d3f4e9")  # fallback

def convert_time(utc_time_str, target_timezone_str):
    try:
        utc_time = datetime.strptime(utc_time_str, "%Y-%m-%dT%H:%M:%S+00:00")
        utc = pytz.utc
        local_tz = pytz.timezone(target_timezone_str)
        return utc.localize(utc_time).astimezone(local_tz).strftime('%Y-%m-%d %I:%M %p (%Z)')
    except:
        return "N/A"

def create_map(lat, lon, flight_number, show_route=False):
    # If flight is airborne, show live location
    map_flight = folium.Map(location=[lat, lon], zoom_start=5)

    # Mark the flight's live position
    folium.Marker(
        [lat, lon],
        popup=f"Flight {flight_number}",
        tooltip="Live Location ✈️",
        icon=folium.Icon(color='blue', icon='plane', prefix='fa')
    ).add_to(map_flight)
    
    if show_route:
        # Fallback route: from departure to destination (Mumbai to Frankfurt)
        folium.PolyLine([(19.0886, 72.8683), (50.1109, 8.6821)], color='green', weight=2.5, opacity=1).add_to(map_flight)
    
    filename = f"{flight_number}_live_map.html"
    map_flight.save(filename)
    webbrowser.open(filename)

def track_flight(flight_number, api_key):
    url = f"http://api.aviationstack.com/v1/flights?access_key={api_key}&flight_iata={flight_number}"
    
    try:
        response = requests.get(url)
        data = response.json()

        if 'data' in data and len(data['data']) > 0:
            flight = data['data'][0]

            dep_time_utc = flight['departure']['scheduled']
            arr_time_utc = flight['arrival']['scheduled']
            dep_city = flight['departure']['airport']
            arr_city = flight['arrival']['airport']
            dep_code = flight['departure']['iata']
            arr_code = flight['arrival']['iata']
            dep_local = convert_time(dep_time_utc, "Asia/Kolkata")
            arr_local = convert_time(arr_time_utc, "Europe/Berlin")

            print("\n✈️  Flight Information")
            print(f"Airline       : {flight['airline']['name']}")
            print(f"Flight Number : {flight['flight']['iata']}")
            print(f"Status        : {flight['flight_status'].capitalize()}")
    
            print(f"From          : {dep_city} ({dep_code})")
            print(f"To            : {arr_city} ({arr_code})")
            print(f"Departure     : {dep_local}")
            print(f"Arrival       : {arr_local}")

            # Check live coordinates
            lat = flight['live']['latitude'] if flight['live'] else None
            lon = flight['live']['longitude'] if flight['live'] else None

            if lat and lon:
                print(f"📍 Live Coordinates: {lat}, {lon}")
                print("🌍 Opening live location map in your browser...")
                create_map(lat, lon, flight_number)
            else:
                print("🛑 Live location not available yet. Flight might not be airborne.")
                # Fallback route map (Mumbai to Frankfurt)
                create_map(19.0886, 72.8683, flight_number, show_route=True)

        else:
            print("❌ No flight data found. Please check the flight number.")
    except Exception as e:
        print(f"⚠️  Error: {e}")

if __name__ == "__main__":
    flight_num = input("Enter Flight Number (e.g., LH8360): ").strip().upper()
    track_flight(flight_num, API_KEY)
