"""Weather service layer for fetching weather data."""

import logging
from typing import Optional
from datetime import datetime, timedelta
import httpx

from .config import settings
from .models import WeatherData


logger = logging.getLogger(__name__)


class WeatherServiceError(Exception):
    """Base exception for weather service errors."""
    pass


class CityNotFoundError(WeatherServiceError):
    """Exception raised when city is not found."""
    pass


class APIConnectionError(WeatherServiceError):
    """Exception raised when API connection fails."""
    pass


class WeatherCache:
    """Simple in-memory cache for weather data."""

    def __init__(self, ttl_seconds: int = 300):
        self._cache: dict[str, tuple[WeatherData, datetime]] = {}
        self._ttl_seconds = ttl_seconds

    def get(self, city: str) -> Optional[WeatherData]:
        """Get cached weather data if available and not expired."""
        city_key = city.lower()
        if city_key in self._cache:
            data, timestamp = self._cache[city_key]
            if datetime.utcnow() - timestamp < timedelta(seconds=self._ttl_seconds):
                logger.info(f"Cache hit for city: {city}")
                return data
            else:
                logger.info(f"Cache expired for city: {city}")
                del self._cache[city_key]
        return None

    def set(self, city: str, data: WeatherData) -> None:
        """Cache weather data for a city."""
        city_key = city.lower()
        self._cache[city_key] = (data, datetime.utcnow())
        logger.info(f"Cached weather data for city: {city}")

    def clear(self) -> None:
        """Clear all cached data."""
        self._cache.clear()
        logger.info("Weather cache cleared")


class WeatherService:
    """Service for fetching weather data from OpenWeatherMap API."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.weather_api_key
        self.base_url = settings.weather_api_base_url
        self.cache = WeatherCache(ttl_seconds=settings.cache_ttl_seconds)

    async def get_weather(self, city: str) -> WeatherData:
        """
        Fetch weather data for a given city.

        Args:
            city: City name to query

        Returns:
            WeatherData object with current weather information

        Raises:
            CityNotFoundError: If the city is not found
            APIConnectionError: If unable to connect to weather API
            WeatherServiceError: For other API errors
        """
        # Check cache first
        cached_data = self.cache.get(city)
        if cached_data:
            return cached_data

        # If no API key, return mock data for testing
        if not self.api_key:
            logger.warning("No API key configured, returning mock data")
            return self._get_mock_weather(city)

        # Fetch from API
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.base_url}/weather",
                    params={
                        "q": city,
                        "appid": self.api_key,
                        "units": "metric"
                    }
                )

                if response.status_code == 404:
                    logger.error(f"City not found: {city}")
                    raise CityNotFoundError(f"City '{city}' not found")

                if response.status_code == 401:
                    logger.error("Invalid API key")
                    raise WeatherServiceError("Invalid API key")

                if response.status_code != 200:
                    logger.error(f"API error: {response.status_code} - {response.text}")
                    raise WeatherServiceError(f"Weather API error: {response.status_code}")

                data = response.json()
                weather_data = self._parse_api_response(data)

                # Cache the result
                self.cache.set(city, weather_data)

                return weather_data

        except httpx.TimeoutException:
            logger.error(f"API request timeout for city: {city}")
            raise APIConnectionError("Weather API request timed out")
        except httpx.RequestError as e:
            logger.error(f"API connection error: {str(e)}")
            raise APIConnectionError(f"Failed to connect to weather API: {str(e)}")
        except (CityNotFoundError, WeatherServiceError):
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching weather data: {str(e)}")
            raise WeatherServiceError(f"Unexpected error: {str(e)}")

    def _parse_api_response(self, data: dict) -> WeatherData:
        """Parse OpenWeatherMap API response into WeatherData model."""
        return WeatherData(
            city=data["name"],
            country=data["sys"]["country"],
            temperature=round(data["main"]["temp"], 1),
            feels_like=round(data["main"]["feels_like"], 1),
            conditions=data["weather"][0]["main"],
            description=data["weather"][0]["description"],
            humidity=data["main"]["humidity"],
            wind_speed=round(data["wind"]["speed"], 1),
            pressure=data["main"]["pressure"],
            timestamp=datetime.utcnow()
        )

    def _get_mock_weather(self, city: str) -> WeatherData:
        """Return mock weather data for testing purposes."""
        return WeatherData(
            city=city,
            country="XX",
            temperature=20.0,
            feels_like=19.0,
            conditions="Clear",
            description="clear sky",
            humidity=60,
            wind_speed=3.5,
            pressure=1013,
            timestamp=datetime.utcnow()
        )


# Global weather service instance
weather_service = WeatherService()
