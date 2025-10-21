"""Data models for the weather application."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class WeatherData(BaseModel):
    """Weather data model."""

    city: str = Field(..., description="City name")
    country: str = Field(..., description="Country code")
    temperature: float = Field(..., description="Temperature in Celsius")
    feels_like: float = Field(..., description="Feels like temperature in Celsius")
    conditions: str = Field(..., description="Weather conditions (Clear, Cloudy, etc.)")
    description: str = Field(..., description="Detailed weather description")
    humidity: int = Field(..., description="Humidity percentage")
    wind_speed: float = Field(..., description="Wind speed in m/s")
    pressure: int = Field(..., description="Atmospheric pressure in hPa")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Data timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "city": "London",
                "country": "GB",
                "temperature": 15.5,
                "feels_like": 14.2,
                "conditions": "Clouds",
                "description": "overcast clouds",
                "humidity": 72,
                "wind_speed": 4.5,
                "pressure": 1013,
                "timestamp": "2025-10-21T12:00:00"
            }
        }


class WeatherResponse(BaseModel):
    """API response model for weather data."""

    success: bool = Field(..., description="Request success status")
    data: Optional[WeatherData] = Field(None, description="Weather data")
    error: Optional[str] = Field(None, description="Error message if request failed")


class ErrorResponse(BaseModel):
    """API error response model."""

    success: bool = False
    error: str = Field(..., description="Error message")
