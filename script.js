// COMPLETE Weather App with Automatic Location Detection
class WeatherApp {
    constructor() {
        this.baseURL = 'http://localhost:5000/api';
        this.currentLocation = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.detectAndLoadWeather();
    }

    bindEvents() {
        const refreshBtn = document.getElementById('refreshBtn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => this.refreshAll());
        }

        // Note: Get Location button is bound dynamically in updateLocationDisplay()
    }

    showLoading() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.classList.add('show');
        }
    }

    hideLoading() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.classList.remove('show');
        }
    }

    showError(message) {
        const errorElement = document.getElementById('errorMessage');
        const errorText = document.getElementById('errorText');

        if (errorElement && errorText) {
            errorText.textContent = message;
            errorElement.classList.add('show');

            setTimeout(() => {
                this.hideError();
            }, 5000);
        }
    }

    hideError() {
        const errorElement = document.getElementById('errorMessage');
        if (errorElement) {
            errorElement.classList.remove('show');
        }
    }

    async detectAndLoadWeather() {
        this.showLoading();

        // Try browser geolocation first (most accurate)
        if (navigator.geolocation) {
            console.log('Requesting browser location...');

            navigator.geolocation.getCurrentPosition(
                // Success callback
                async (position) => {
                    console.log('Browser location obtained:', position.coords);
                    this.currentLocation = {
                        latitude: position.coords.latitude,
                        longitude: position.coords.longitude,
                        source: 'GPS'
                    };
                    await this.loadAllWeatherData();
                },
                // Error callback
                async (error) => {
                    console.log('Browser location failed:', error.message);
                    console.log('Falling back to IP-based location...');
                    await this.loadAllWeatherData(); // Backend will use IP location
                },
                // Options
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 300000 // Cache for 5 minutes
                }
            );
        } else {
            console.log('Geolocation not supported, using IP-based location');
            await this.loadAllWeatherData();
        }
    }

    async loadAllWeatherData() {
        try {
            await Promise.all([
                this.loadCurrentWeather(),
                this.loadForecast()
            ]);
            this.hideLoading();
        } catch (error) {
            console.error('Error loading weather data:', error);
            this.hideLoading();
            this.showError('Failed to load weather data. Please check your connection.');
        }
    }

    buildAPIUrl(endpoint) {
        let url = `${this.baseURL}${endpoint}`;

        // Add coordinates if available from GPS
        if (this.currentLocation && this.currentLocation.latitude) {
            url += `?lat=${this.currentLocation.latitude}&lon=${this.currentLocation.longitude}`;
        }
        // Otherwise, backend will use IP-based location

        return url;
    }

    async fetchWithTimeout(url, timeout = 10000) {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), timeout);

        try {
            const response = await fetch(url, {
                signal: controller.signal,
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            clearTimeout(timeoutId);
            return response;
        } catch (error) {
            clearTimeout(timeoutId);
            throw error;
        }
    }

    async loadCurrentWeather() {
        try {
            const url = this.buildAPIUrl('/current');
            console.log('Fetching current weather from:', url);

            const response = await this.fetchWithTimeout(url);

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            console.log('Current weather data:', data);

            this.displayCurrentWeather(data);

            // Update location display
            if (data.location) {
                this.updateLocationDisplay(data.location);
            }
        } catch (error) {
            console.error('Error loading current weather:', error);
            this.showError('Failed to load current weather. Please try refreshing.');
        }
    }

    displayCurrentWeather(data) {
        if (data.success && data.current_weather) {
            const weather = data.current_weather;

            document.getElementById('currentIcon').textContent = weather.icon;
            document.getElementById('currentTemp').textContent = `${weather.temperature}°C`;
            document.getElementById('currentCondition').textContent = weather.description;
            document.getElementById('currentDate').textContent = `${weather.date} at ${weather.time}`;
            document.getElementById('currentHumidity').textContent = `${weather.humidity}%`;
            document.getElementById('currentWind').textContent = `${weather.wind_speed} km/h`;
            document.getElementById('currentProbability').textContent = `${weather.probability}%`;
        }
    }

    async loadForecast() {
        try {
            const url = this.buildAPIUrl('/forecast');
            console.log('Fetching forecast from:', url);

            const response = await this.fetchWithTimeout(url);

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            console.log('Forecast data:', data);

            this.displayForecast(data);
        } catch (error) {
            console.error('Error loading forecast:', error);
            this.showError('Failed to load forecast. Please try refreshing.');
        }
    }

    displayForecast(data) {
        const container = document.getElementById('forecastContainer');
        if (!container) return;

        if (data.success && data.forecast) {
            container.innerHTML = '';

            data.forecast.forEach((day, index) => {
                const card = this.createForecastCard(day, index === 0);
                container.appendChild(card);
            });
        }
    }

    createForecastCard(dayData, isToday) {
        const card = document.createElement('div');
        card.className = 'forecast-card';

        // Show "Today" for first day
        const displayDay = isToday ? 'Today' : dayData.day;

        card.innerHTML = `
            <div class="day">${displayDay}</div>
            <div class="weather-icon">${dayData.icon}</div>
            <div class="temperature">${dayData.temperature}°C</div>
            <div class="condition">${dayData.description || dayData.condition}</div>
            <div class="temp-range" style="font-size: 0.85rem; color: #666; margin-top: 5px;">
                ${dayData.temp_min}° - ${dayData.temp_max}°
            </div>
            <div class="probability">${dayData.probability}%</div>
        `;

        return card;
    }

    updateLocationDisplay(location) {
        const headerContent = document.querySelector('.header-content');
        if (!headerContent) return;

        let locationDisplay = document.getElementById('locationDisplay');

        if (!locationDisplay) {
            locationDisplay = document.createElement('div');
            locationDisplay.id = 'locationDisplay';
            locationDisplay.style.cssText = `
                font-size: 1rem;
                margin-top: 10px;
                margin-bottom: 15px;
                opacity: 0.95;
                font-weight: 500;
                color: white;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 10px;
                flex-wrap: wrap;
            `;

            // Insert before refresh button
            const refreshBtn = headerContent.querySelector('.refresh-btn');
            if (refreshBtn) {
                headerContent.insertBefore(locationDisplay, refreshBtn);
            } else {
                headerContent.appendChild(locationDisplay);
            }
        }

        // Show location with icon and details
        const locationSource = this.currentLocation && this.currentLocation.source === 'GPS' ? '📍' : '🌐';
        const city = location.city || 'Unknown';
        const country = location.country || 'Unknown';
        const coords = `${location.latitude?.toFixed(4)}, ${location.longitude?.toFixed(4)}`;

        locationDisplay.innerHTML = `
            <span style="font-size: 1.1rem;">${locationSource} ${city}, ${country}</span>
            <button id="getLocationBtn" style="
                background: rgba(255,255,255,0.2);
                border: 1px solid rgba(255,255,255,0.4);
                color: white;
                padding: 6px 12px;
                border-radius: 20px;
                cursor: pointer;
                font-size: 0.85rem;
                transition: all 0.3s ease;
            " onmouseover="this.style.background='rgba(255,255,255,0.3)';" onmouseout="this.style.background='rgba(255,255,255,0.2)';">
                📍 Get My Location
            </button>
            <span style="font-size: 0.8rem; opacity: 0.8;">(${coords})</span>
        `;

        // Bind click event to the new button
        const getLocationBtn = document.getElementById('getLocationBtn');
        if (getLocationBtn) {
            getLocationBtn.addEventListener('click', () => this.forceLocationDetection());
        }

        console.log(`Location: ${city}, ${country} (${location.latitude}, ${location.longitude})`);
    }

    async forceLocationDetection() {
        console.log('Forcing fresh location detection...');
        this.showLoading();

        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    console.log('Fresh GPS location obtained:', position.coords);
                    this.currentLocation = {
                        latitude: position.coords.latitude,
                        longitude: position.coords.longitude,
                        source: 'GPS',
                        accuracy: position.coords.accuracy
                    };

                    // Show success message
                    this.showError(`✓ Location updated! Accuracy: ${Math.round(position.coords.accuracy)}m`);

                    await this.loadAllWeatherData();
                },
                async (error) => {
                    console.error('GPS location failed:', error.message);

                    let errorMsg = 'Location access denied. ';
                    if (error.code === 1) {
                        errorMsg += 'Please allow location access in browser settings.';
                    } else if (error.code === 2) {
                        errorMsg += 'Location unavailable. Using IP location.';
                    } else {
                        errorMsg += 'Request timeout. Using IP location.';
                    }

                    this.showError(errorMsg);
                    await this.loadAllWeatherData();
                },
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 0 // Force fresh location, no cache
                }
            );
        } else {
            this.showError('Geolocation not supported by your browser');
            await this.loadAllWeatherData();
        }
    }

    async refreshAll() {
        this.showLoading();

        try {
            // Re-detect location on refresh
            await this.detectAndLoadWeather();
        } catch (error) {
            console.error('Error refreshing data:', error);
            this.hideLoading();
            this.showError('Failed to refresh weather data');
        }
    }
}

// Global error handler function
window.hideError = function() {
    const errorElement = document.getElementById('errorMessage');
    if (errorElement) {
        errorElement.classList.remove('show');
    }
};

// Initialize app when DOM is ready
let weatherApp;
document.addEventListener('DOMContentLoaded', () => {
    console.log('Weather App Initializing...');
    weatherApp = new WeatherApp();
    window.weatherApp = weatherApp;
});

// Handle online/offline events
window.addEventListener('online', () => {
    console.log('Connection restored. Refreshing data...');
    if (window.weatherApp) {
        window.weatherApp.showError('Connection restored! Refreshing data...');
        setTimeout(() => {
            window.weatherApp.refreshAll();
        }, 1000);
    }
});

window.addEventListener('offline', () => {
    console.log('Connection lost.');
    if (window.weatherApp) {
        window.weatherApp.showError('You are offline. Showing last known data.');
    }
});