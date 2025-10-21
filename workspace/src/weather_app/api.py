"""FastAPI application for weather service."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .models import WeatherResponse, ErrorResponse, WeatherData
from .weather_service import (
    weather_service,
    CityNotFoundError,
    APIConnectionError,
    WeatherServiceError
)


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    logger.info("Starting Weather Application API...")
    logger.info(f"API Key configured: {bool(settings.weather_api_key)}")
    yield
    logger.info("Shutting down Weather Application API...")


# Create FastAPI application
app = FastAPI(
    title="Weather Application API",
    description="RESTful API for querying weather information",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.

    Returns:
        dict: Health status
    """
    return {
        "status": "ok",
        "service": "weather-api",
        "version": "1.0.0"
    }


@app.get(
    "/weather",
    response_model=WeatherResponse,
    responses={
        200: {"description": "Weather data retrieved successfully"},
        400: {"model": ErrorResponse, "description": "Invalid city name"},
        404: {"model": ErrorResponse, "description": "City not found"},
        503: {"model": ErrorResponse, "description": "Weather service unavailable"}
    },
    tags=["Weather"]
)
async def get_weather(
    city: str = Query(
        ...,
        min_length=1,
        max_length=100,
        description="City name to query weather for",
        example="London"
    )
):
    """
    Get current weather data for a specified city.

    Args:
        city: City name to query

    Returns:
        WeatherResponse: Weather data or error message

    Raises:
        HTTPException: For various error conditions
    """
    # Validate city name
    city = city.strip()
    if not city:
        logger.warning("Empty city name provided")
        raise HTTPException(
            status_code=400,
            detail="City name cannot be empty"
        )

    # Basic sanitization
    if any(char in city for char in ['<', '>', ';', '&', '|']):
        logger.warning(f"Invalid characters in city name: {city}")
        raise HTTPException(
            status_code=400,
            detail="City name contains invalid characters"
        )

    try:
        logger.info(f"Fetching weather for city: {city}")
        weather_data = await weather_service.get_weather(city)
        logger.info(f"Successfully retrieved weather for: {city}")

        return WeatherResponse(
            success=True,
            data=weather_data,
            error=None
        )

    except CityNotFoundError as e:
        logger.warning(f"City not found: {city}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except APIConnectionError as e:
        logger.error(f"API connection error: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="Weather service temporarily unavailable. Please try again later."
        )

    except WeatherServiceError as e:
        logger.error(f"Weather service error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

    except Exception as e:
        logger.exception(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred"
        )


# Mount static files directory for serving the UI
try:
    app.mount("/static", StaticFiles(directory="/workspace/static"), name="static")

    @app.get("/", tags=["UI"])
    async def serve_index():
        """Serve the main UI page."""
        return FileResponse("/workspace/static/index.html")

except RuntimeError:
    # Static directory doesn't exist yet
    logger.warning("Static directory not found, UI endpoints not available")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "weather_app.api:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload
    )
