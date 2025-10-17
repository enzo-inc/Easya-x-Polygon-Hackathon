"""
FastAPI Backend Service for LangGraph Weather Agent
Provides REST API endpoints to interact with the weather agent
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from langgraph_agent import create_weather_agent
from langchain_core.messages import HumanMessage
import uvicorn


# Pydantic models for request/response
class WeatherRequest(BaseModel):
    """Request model for weather queries"""
    query: str
    cities: Optional[List[str]] = None


class WeatherResponse(BaseModel):
    """Response model for weather data"""
    response: str
    cities_queried: List[str]
    weather_data: dict


# Initialize FastAPI app
app = FastAPI(
    title="Weather Agent API",
    description="LangGraph-based weather agent API",
    version="1.0.0"
)

# Add CORS middleware to allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the weather agent
weather_agent = create_weather_agent()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Weather Agent API",
        "version": "1.0.0",
        "endpoints": {
            "weather": "/weather",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "weather-agent-api"
    }


@app.post("/weather", response_model=WeatherResponse)
async def get_weather(request: WeatherRequest):
    """
    Get weather information for specified cities

    Args:
        request: WeatherRequest containing the query and optional city list

    Returns:
        WeatherResponse with formatted weather data
    """
    try:
        # Construct the query
        query = request.query
        if request.cities:
            cities_str = ", ".join(request.cities)
            query = f"Get weather for {cities_str}"

        # Create initial state
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "city_requests": [],
            "weather_data": {}
        }

        # Invoke the agent
        result = weather_agent.invoke(initial_state)

        # Extract the response
        final_message = result["messages"][-1]
        response_text = final_message.content

        return WeatherResponse(
            response=response_text,
            cities_queried=result["city_requests"],
            weather_data=result["weather_data"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/weather/city/{city_code}")
async def get_weather_by_city(city_code: str):
    """
    Get weather for a specific city by code

    Args:
        city_code: City code (sf, ldn, xyz)

    Returns:
        Weather data for the specified city
    """
    try:
        city_map = {
            "sf": "San Francisco",
            "ldn": "London",
            "xyz": "XYZ"
        }

        if city_code.lower() not in city_map:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid city code. Valid codes: {', '.join(city_map.keys())}"
            )

        # Create query for specific city
        query = f"Get weather for {city_code}"

        initial_state = {
            "messages": [HumanMessage(content=query)],
            "city_requests": [],
            "weather_data": {}
        }

        # Invoke the agent
        result = weather_agent.invoke(initial_state)

        # Extract weather data for the requested city
        city_name = city_map[city_code.lower()]
        weather_data = result["weather_data"].get(city_name, {})

        if not weather_data:
            raise HTTPException(status_code=404, detail=f"Weather data not found for {city_name}")

        return {
            "city": city_name,
            "data": weather_data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/cities")
async def list_cities():
    """
    List all available cities

    Returns:
        List of available city codes and names
    """
    return {
        "cities": [
            {"code": "sf", "name": "San Francisco"},
            {"code": "ldn", "name": "London"},
            {"code": "xyz", "name": "XYZ"}
        ]
    }


if __name__ == "__main__":
    # Run the FastAPI server
    uvicorn.run(
        "fastapi_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
