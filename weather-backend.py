# Weather Forecast Backend with Real-Time API Integration
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
import requests
from datetime import datetime, timedelta
import random

app = Flask(__name__)
CORS(app)

class WeatherPredictor:
    def __init__(self):
        self.base_url = "https://api.open-meteo.com/v1/forecast"
        
        # WMO Weather interpretation codes mapping
        self.weather_code_map = {
            0: {'condition': 'sunny', 'icon': '☀️', 'description': 'Clear sky'},
            1: {'condition': 'sunny', 'icon': '🌤️', 'description': 'Mainly clear'},
            2: {'condition': 'cloudy', 'icon': '⛅', 'description': 'Partly cloudy'},
            3: {'condition': 'cloudy', 'icon': '☁️', 'description': 'Overcast'},
            45: {'condition': 'cloudy', 'icon': '🌫️', 'description': 'Foggy'},
            48: {'condition': 'cloudy', 'icon': '🌫️', 'description': 'Depositing rime fog'},
            51: {'condition': 'rainy', 'icon': '🌦️', 'description': 'Light drizzle'},
            53: {'condition': 'rainy', 'icon': '🌧️', 'description': 'Moderate drizzle'},
            55: {'condition': 'rainy', 'icon': '🌧️', 'description': 'Dense drizzle'},
            61: {'condition': 'rainy', 'icon': '🌧️', 'description': 'Slight rain'},
            63: {'condition': 'rainy', 'icon': '🌧️', 'description': 'Moderate rain'},
            65: {'condition': 'rainy', 'icon': '🌧️', 'description': 'Heavy rain'},
            71: {'condition': 'rainy', 'icon': '🌨️', 'description': 'Slight snow'},
            73: {'condition': 'rainy', 'icon': '🌨️', 'description': 'Moderate snow'},
            75: {'condition': 'rainy', 'icon': '🌨️', 'description': 'Heavy snow'},
            77: {'condition': 'rainy', 'icon': '🌨️', 'description': 'Snow grains'},
            80: {'condition': 'rainy', 'icon': '🌦️', 'description': 'Slight rain showers'},
            81: {'condition': 'rainy', 'icon': '🌧️', 'description': 'Moderate rain showers'},
            82: {'condition': 'rainy', 'icon': '🌧️', 'description': 'Violent rain showers'},
            85: {'condition': 'rainy', 'icon': '🌨️', 'description': 'Slight snow showers'},
            86: {'condition': 'rainy', 'icon': '🌨️', 'description': 'Heavy snow showers'},
            95: {'condition': 'stormy', 'icon': '⛈️', 'description': 'Thunderstorm'},
            96: {'condition': 'stormy', 'icon': '⛈️', 'description': 'Thunderstorm with slight hail'},
            99: {'condition': 'stormy', 'icon': '⛈️', 'description': 'Thunderstorm with heavy hail'}
        }
    
    def get_real_weather_data(self, latitude=28.6139, longitude=77.2090):
        """Fetch real weather data from Open-Meteo API (Default: Delhi, India)"""
        try:
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "daily": [
                    "weathercode",
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_probability_max",
                    "windspeed_10m_max"
                ],
                "current_weather": True,
                "timezone": "auto",
                "forecast_days": 7
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching weather data: {e}")
            return None
    
    def process_weather_data(self, api_data):
        """Process API data into our format with probability analysis"""
        if not api_data or 'daily' not in api_data:
            return None
        
        daily = api_data['daily']
        forecast = []
        
        for i in range(len(daily['time'])):
            weather_code = daily['weathercode'][i]
            weather_info = self.weather_code_map.get(
                weather_code, 
                self.weather_code_map[0]
            )
            
            # Calculate average temperature
            temp_max = daily['temperature_2m_max'][i]
            temp_min = daily['temperature_2m_min'][i]
            avg_temp = round((temp_max + temp_min) / 2)
            
            # Get precipitation probability (forecast confidence)
            precip_prob = daily.get('precipitation_probability_max', [0])[i] if i < len(daily.get('precipitation_probability_max', [])) else 0
            
            # Get humidity
            humidity = daily.get('relativehumidity_2m_max', [65])[i] if i < len(daily.get('relativehumidity_2m_max', [])) else 65
            
            # Get wind speed
            wind_speed = round(daily['windspeed_10m_max'][i])
            
            # Calculate confidence based on weather code and precipitation probability
            if weather_code in [0, 1]:  # Clear/mainly clear
                confidence = max(100 - precip_prob, 70)
            elif weather_code in [2, 3]:  # Cloudy
                confidence = 75
            elif weather_code >= 61 and weather_code <= 65:  # Rain
                confidence = max(precip_prob, 60)
            elif weather_code >= 95:  # Storms
                confidence = max(precip_prob, 55)
            else:
                confidence = 70
            
            date_obj = datetime.fromisoformat(daily['time'][i])
            
            forecast.append({
                'date': daily['time'][i],
                'day': date_obj.strftime('%A'),
                'condition': weather_info['condition'],
                'temperature': avg_temp,
                'temp_max': round(temp_max),
                'temp_min': round(temp_min),
                'humidity': round(humidity),
                'wind_speed': wind_speed,
                'icon': weather_info['icon'],
                'description': weather_info['description'],
                'probability': round(confidence, 1)
            })
        
        return forecast
    
    def get_current_weather(self, latitude=28.6139, longitude=77.2090):
        """Get current weather from API"""
        api_data = self.get_real_weather_data(latitude, longitude)
        
        if api_data and 'current_weather' in api_data:
            current = api_data['current_weather']
            weather_code = current['weathercode']
            weather_info = self.weather_code_map.get(
                weather_code, 
                self.weather_code_map[0]
            )
            
            # Try to get humidity from daily data (closest estimate)
            humidity = 65
            if 'daily' in api_data and 'relativehumidity_2m_max' in api_data['daily']:
                if len(api_data['daily']['relativehumidity_2m_max']) > 0:
                    humidity = round(api_data['daily']['relativehumidity_2m_max'][0])
            
            # Calculate confidence for current weather (higher for current observations)
            confidence = 90 if weather_code in [0, 1, 2, 3] else 85
            
            return {
                'date': datetime.now().strftime('%Y-%m-%d'),
                'time': datetime.now().strftime('%H:%M'),
                'condition': weather_info['condition'],
                'temperature': round(current['temperature']),
                'humidity': humidity,
                'wind_speed': round(current['windspeed']),
                'icon': weather_info['icon'],
                'description': weather_info['description'],
                'probability': confidence
            }
        
        return None
    
    def get_location_from_ip(self):
        """Get approximate location from IP address"""
        # Try multiple free IP geolocation providers in order of preference
        providers = [
            ('https://ipapi.co/json/', 'ipapi'),
            ('https://ipinfo.io/json', 'ipinfo'),
            ('https://ipwho.is/json/', 'ipwho')
        ]

        for url, name in providers:
            try:
                resp = requests.get(url, timeout=5)
                resp.raise_for_status()
                data = resp.json()

                if name == 'ipapi':
                    lat = data.get('latitude')
                    lon = data.get('longitude')
                    city = data.get('city')
                    country = data.get('country_name')
                elif name == 'ipinfo':
                    # ipinfo returns a 'loc' field like 'lat,lon'
                    loc = data.get('loc')
                    lat = lon = None
                    if loc:
                        parts = loc.split(',')
                        if len(parts) == 2:
                            try:
                                lat = float(parts[0])
                                lon = float(parts[1])
                            except:
                                lat = lon = None
                    city = data.get('city')
                    country = data.get('country')
                elif name == 'ipwho':
                    lat = data.get('latitude')
                    lon = data.get('longitude')
                    city = data.get('city')
                    country = data.get('country')
                else:
                    lat = lon = city = country = None

                if lat is not None and lon is not None:
                    try:
                        lat = float(lat)
                        lon = float(lon)
                    except:
                        # skip if cannot parse
                        continue

                    return {
                        'latitude': lat,
                        'longitude': lon,
                        'city': city or 'Unknown',
                        'country': country or 'Unknown',
                        'source': name
                    }
            except Exception:
                # try next provider
                continue

        # Default to Delhi, India if all geolocation providers fail
        return {
            'latitude': 28.6139,
            'longitude': 77.2090,
            'city': 'Delhi',
            'country': 'India',
            'source': 'default'
        }

    def reverse_geocode(self, latitude, longitude):
        """Attempt to reverse-geocode coordinates to a city and country using Nominatim (OpenStreetMap)."""
        try:
            url = 'https://nominatim.openstreetmap.org/reverse'
            params = {
                'format': 'jsonv2',
                'lat': latitude,
                'lon': longitude,
                'zoom': 10,
                'addressdetails': 1
            }
            headers = {'User-Agent': 'weather-forecast-app/1.0 (+https://example.com)'}
            resp = requests.get(url, params=params, headers=headers, timeout=5)
            resp.raise_for_status()
            data = resp.json()
            addr = data.get('address', {})

            # Try common fields for city-like names
            city = addr.get('city') or addr.get('town') or addr.get('village') or addr.get('municipality') or addr.get('county')
            country = addr.get('country')

            return {
                'city': city or 'Unknown',
                'country': country or 'Unknown',
                'source': 'nominatim'
            }
        except Exception:
            return {'city': 'Unknown', 'country': 'Unknown', 'source': 'nominatim-failed'}

# Initialize predictor
predictor = WeatherPredictor()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/forecast')
def get_forecast():
    """API endpoint to get real weather forecast"""
    try:
        # Get latitude and longitude from query params or use IP-based location
        lat = request.args.get('lat', type=float)
        lon = request.args.get('lon', type=float)
        
        if lat is None or lon is None:
            # Use IP-based geolocation
            location = predictor.get_location_from_ip()
            lat = location['latitude']
            lon = location['longitude']
            city = location['city']
            country = location['country']
        else:
                # If coordinates were provided, try reverse geocoding to obtain a human-readable location
                geo = predictor.reverse_geocode(lat, lon)
                city = geo.get('city') or request.args.get('city', 'Unknown')
                country = geo.get('country') or request.args.get('country', 'Unknown')
        
        api_data = predictor.get_real_weather_data(lat, lon)
        forecast = predictor.process_weather_data(api_data)
        
        if forecast:
            return jsonify({
                'success': True,
                'forecast': forecast,
                'location': {
                    'latitude': lat,
                    'longitude': lon,
                    'city': city,
                    'country': country
                },
                'generated_at': datetime.now().isoformat(),
                'source': 'Open-Meteo API (Real-Time Data)'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to fetch weather data'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/current')
def get_current():
    """API endpoint to get current weather"""
    try:
        lat = request.args.get('lat', type=float)
        lon = request.args.get('lon', type=float)
        
        if lat is None or lon is None:
            location = predictor.get_location_from_ip()
            lat = location['latitude']
            lon = location['longitude']
            city = location['city']
            country = location['country']
        else:
                # If coordinates provided by the client, attempt reverse geocoding
                geo = predictor.reverse_geocode(lat, lon)
                city = geo.get('city') or request.args.get('city', 'Unknown')
                country = geo.get('country') or request.args.get('country', 'Unknown')
        
        current_weather = predictor.get_current_weather(lat, lon)
        
        if current_weather:
            return jsonify({
                'success': True,
                'current_weather': current_weather,
                'location': {
                    'latitude': lat,
                    'longitude': lon,
                    'city': city,
                    'country': country
                },
                'source': 'Open-Meteo API (Real-Time Data)'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to fetch current weather'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/location')
def get_location():
    """API endpoint to get user's approximate location"""
    try:
        location = predictor.get_location_from_ip()
        return jsonify({
            'success': True,
            'location': location
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)