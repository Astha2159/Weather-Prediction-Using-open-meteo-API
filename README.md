# Weather Prediction Using Open-Meteo API

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.3.2-000000?style=flat&logo=flask&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=flat&logo=javascript&logoColor=black)
![API](https://img.shields.io/badge/Data-Open--Meteo-2D9CDB?style=flat)

A responsive weather dashboard that provides real-time conditions and a seven-day forecast using the free Open-Meteo API. The application uses browser GPS coordinates when permission is granted and falls back to approximate IP-based location.

## Features

- Live temperature, humidity, wind speed, weather condition, and forecast confidence
- Seven-day forecast with maximum and minimum temperatures
- Automatic browser geolocation with IP-location fallback
- Reverse geocoding for coordinate-based location names
- WMO weather-code mapping with weather icons and descriptions
- Responsive layout for desktop and mobile browsers
- Loading states, refresh controls, offline detection, and error notifications
- No API key or paid weather service required

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Backend | Python, Flask, Flask-CORS |
| HTTP client | Requests |
| Weather data | [Open-Meteo Forecast API](https://open-meteo.com/) |
| Location lookup | Browser Geolocation API and public IP geolocation providers |
| Reverse geocoding | OpenStreetMap Nominatim |

## How It Works

1. The frontend requests a location from the browser.
2. If location access is available, GPS coordinates are sent to the Flask backend.
3. Without browser location access, the backend estimates the user's location from their IP address.
4. The backend requests forecast data from Open-Meteo.
5. Weather codes and forecast values are processed and returned as JSON.
6. The frontend renders the current weather and seven-day forecast.

## Project Structure

```text
Weather-Prediction-Using-open-meteo-API/
├── index.html           # Application markup
├── style.css            # Responsive interface styles
├── script.js            # Frontend logic and API integration
├── weather-backend.py   # Flask API and weather processing
└── requirements.txt     # Python dependencies
```

## Getting Started

### Prerequisites

- Python 3.8 or newer
- Internet access
- A modern web browser

### 1. Clone the repository

```bash
git clone https://github.com/Astha2159/Weather-Prediction-Using-open-meteo-API.git
cd Weather-Prediction-Using-open-meteo-API
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the backend

```bash
python weather-backend.py
```

The API will start at `http://localhost:5000`.

### 5. Start the frontend

Because the frontend communicates with the backend over HTTP, serve the project files through a local static server:

```bash
python -m http.server 8080
```

Then open `http://localhost:8080` in your browser.

> Browser location access works best over `localhost` or HTTPS.

## API Endpoints

All endpoints accept optional `lat` and `lon` query parameters. If coordinates are omitted, the backend attempts IP-based geolocation and falls back to Delhi, India.

### Get the seven-day forecast

```http
GET /api/forecast
GET /api/forecast?lat=28.6139&lon=77.2090
```

### Get current weather

```http
GET /api/current
GET /api/current?lat=28.6139&lon=77.2090
```

### Get the detected location

```http
GET /api/location
```

## Example Response

```json
{
  "success": true,
  "forecast": [
    {
      "date": "2026-12-15",
      "day": "Tuesday",
      "condition": "sunny",
      "temperature": 22,
      "temp_max": 26,
      "temp_min": 18,
      "humidity": 65,
      "wind_speed": 12,
      "icon": "☀️",
      "description": "Clear sky",
      "probability": 90
    }
  ],
  "location": {
    "latitude": 28.6139,
    "longitude": 77.2090,
    "city": "Delhi",
    "country": "India"
  },
  "source": "Open-Meteo API (Real-Time Data)"
}
```

## Configuration

The frontend backend URL is configured in `script.js`:

```javascript
this.baseURL = 'http://localhost:5000/api';
```

To deploy the application on another host, update this value to the public backend URL.

The backend defaults to Delhi, India at `28.6139, 77.2090` if coordinate and location detection are unavailable.

## Troubleshooting

**The frontend does not load weather data**

- Confirm that `weather-backend.py` is running on port 5000.
- Confirm that the frontend is open through `http://localhost:8080`.
- Check the browser developer console for CORS or network errors.

**The app shows an unknown or incorrect location**

- Allow location permission in the browser and use the **Get My Location** button.
- IP-based location is approximate and may resolve to a nearby region.
- Verify that the backend can access IP geolocation and Nominatim services.

**The backend exits or dependencies are missing**

- Recreate the virtual environment and install `requirements.txt`.
- Make sure no other process is already using port 5000.

## Security and Privacy

Browser geolocation is used only to request weather for the user's coordinates. The backend does not persist location or weather data in a database. Public IP geolocation and reverse-geocoding providers receive location requests necessary to provide that functionality.

## Contributing

Contributions are welcome:

1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes.
4. Open a pull request with a clear description.

## Acknowledgments

- [Open-Meteo](https://open-meteo.com/) for free weather forecast data
- [OpenStreetMap Nominatim](https://nominatim.org/) for reverse geocoding
- [Font Awesome](https://fontawesome.com/) for interface icons
