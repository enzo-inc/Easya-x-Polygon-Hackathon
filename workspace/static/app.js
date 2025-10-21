// Weather Application Frontend JavaScript

const weatherForm = document.getElementById('weather-form');
const cityInput = document.getElementById('city-input');
const searchBtn = document.getElementById('search-btn');
const errorMessage = document.getElementById('error-message');
const weatherResult = document.getElementById('weather-result');

// State management
let isLoading = false;

// Event listeners
weatherForm.addEventListener('submit', handleSubmit);

/**
 * Handle form submission
 */
async function handleSubmit(event) {
    event.preventDefault();

    if (isLoading) return;

    const city = cityInput.value.trim();
    if (!city) {
        showError('Please enter a city name');
        return;
    }

    await fetchWeather(city);
}

/**
 * Fetch weather data from the API
 */
async function fetchWeather(city) {
    setLoading(true);
    hideError();
    hideWeatherResult();

    try {
        const response = await fetch(`/weather?city=${encodeURIComponent(city)}`);
        const data = await response.json();

        if (response.ok && data.success) {
            displayWeather(data.data);
        } else {
            const errorMsg = data.error || 'Failed to fetch weather data';
            showError(errorMsg);
        }
    } catch (error) {
        console.error('Error fetching weather:', error);
        showError('Unable to connect to the weather service. Please try again later.');
    } finally {
        setLoading(false);
    }
}

/**
 * Display weather data
 */
function displayWeather(data) {
    // Update city name and country
    document.getElementById('city-name').textContent = `${data.city}, ${data.country}`;

    // Update timestamp
    const timestamp = new Date(data.timestamp);
    document.getElementById('timestamp').textContent = `Last updated: ${formatTimestamp(timestamp)}`;

    // Update temperature and conditions
    document.getElementById('temperature').textContent = Math.round(data.temperature);
    document.getElementById('conditions').textContent = data.conditions;
    document.getElementById('description').textContent = data.description;

    // Update details
    document.getElementById('feels-like').textContent = `${Math.round(data.feels_like)}°C`;
    document.getElementById('humidity').textContent = `${data.humidity}%`;
    document.getElementById('wind-speed').textContent = `${data.wind_speed} m/s`;
    document.getElementById('pressure').textContent = `${data.pressure} hPa`;

    // Show the weather result
    showWeatherResult();
}

/**
 * Format timestamp to readable format
 */
function formatTimestamp(date) {
    const options = {
        hour: '2-digit',
        minute: '2-digit',
        hour12: true
    };
    return date.toLocaleTimeString('en-US', options);
}

/**
 * Show error message
 */
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
}

/**
 * Hide error message
 */
function hideError() {
    errorMessage.style.display = 'none';
}

/**
 * Show weather result
 */
function showWeatherResult() {
    weatherResult.style.display = 'block';
}

/**
 * Hide weather result
 */
function hideWeatherResult() {
    weatherResult.style.display = 'none';
}

/**
 * Set loading state
 */
function setLoading(loading) {
    isLoading = loading;
    searchBtn.disabled = loading;

    const btnText = searchBtn.querySelector('.btn-text');
    const btnLoading = searchBtn.querySelector('.btn-loading');

    if (loading) {
        btnText.style.display = 'none';
        btnLoading.style.display = 'inline';
    } else {
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
    }
}

// Optional: Auto-focus on city input when page loads
window.addEventListener('load', () => {
    cityInput.focus();
});
