# LangGraph Weather Agent

A complete LangGraph agent implementation with FastAPI backend and CLI interface for fetching weather information across multiple cities.

## Architecture

This implementation follows the diagram architecture with:

- **LangGraph Agent**: Core agent with parallel tool execution for weather queries
- **Weather Tools**: Three independent tools for fetching weather (SF, LDN, XYZ)
- **FastAPI Backend**: REST API server for agent interaction
- **UI Client**: Command-line interface for user interaction

## Components

### 1. LangGraph Agent (`langgraph_agent.py`)
- Implements a stateful agent using LangGraph
- Supports parallel tool execution for multiple cities
- Three weather tools: San Francisco (SF), London (LDN), and XYZ
- State management with message history and weather data

### 2. FastAPI Server (`fastapi_server.py`)
- REST API endpoints for weather queries
- CORS-enabled for frontend integration
- Endpoints:
  - `POST /weather` - Query weather with natural language
  - `GET /weather/city/{city_code}` - Get weather for specific city
  - `GET /cities` - List available cities
  - `GET /health` - Health check

### 3. UI Client (`ui_client.py`)
- Interactive command-line interface
- Menu-driven interaction
- Options for querying all cities, specific cities, or custom queries
- Error handling and formatted output

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Usage

### Step 1: Start the FastAPI Server

```bash
python fastapi_server.py
```

The server will start on `http://localhost:8000`

### Step 2: Run the UI Client

In a new terminal:

```bash
python ui_client.py
```

### Step 3: Use the Interactive Menu

The UI provides several options:
1. Get weather for all cities
2. Get weather for specific city (sf, ldn, or xyz)
3. List available cities
4. Custom query
5. Health check
6. Exit

## Direct Agent Usage

You can also use the agent directly:

```python
from langgraph_agent import create_weather_agent
from langchain_core.messages import HumanMessage

# Create agent
agent = create_weather_agent()

# Run query
initial_state = {
    "messages": [HumanMessage(content="Get weather for all cities")],
    "city_requests": [],
    "weather_data": {}
}

result = agent.invoke(initial_state)
print(result["messages"][-1].content)
```

## API Examples

### Using curl

```bash
# Get weather for all cities
curl -X POST http://localhost:8000/weather \
  -H "Content-Type: application/json" \
  -d '{"query": "Get weather for all cities"}'

# Get weather for specific city
curl http://localhost:8000/weather/city/sf

# List available cities
curl http://localhost:8000/cities

# Health check
curl http://localhost:8000/health
```

### Using Python requests

```python
import requests

# Query weather
response = requests.post(
    "http://localhost:8000/weather",
    json={"query": "Get weather for SF and LDN"}
)
print(response.json())

# Get specific city
response = requests.get("http://localhost:8000/weather/city/ldn")
print(response.json())
```

## Features

- **Parallel Tool Execution**: Agent can call multiple weather tools simultaneously
- **Stateful Processing**: Maintains conversation history and accumulated data
- **RESTful API**: Clean API design with proper error handling
- **Interactive UI**: User-friendly command-line interface
- **Extensible**: Easy to add new cities or weather sources

## Extending the Agent

### Adding a New City

1. Add a new tool in `langgraph_agent.py`:

```python
@tool
def get_weather_in_nyc() -> dict:
    """Get current weather in New York City (NYC)"""
    return {
        "city": "New York",
        "temperature": 70,
        "condition": "Clear",
        "humidity": 60,
        "timestamp": datetime.now().isoformat()
    }
```

2. Add the tool to the `weather_tools` list
3. Update the `call_agent` function to handle the new city
4. Update the FastAPI server city mappings

### Integrating Real Weather API

Replace the mock data in weather tools with actual API calls:

```python
@tool
def get_weather_in_sf() -> dict:
    """Get current weather in San Francisco"""
    api_key = os.getenv("WEATHER_API_KEY")
    response = requests.get(
        f"https://api.weatherapi.com/v1/current.json?key={api_key}&q=San Francisco"
    )
    data = response.json()
    return {
        "city": "San Francisco",
        "temperature": data["current"]["temp_f"],
        "condition": data["current"]["condition"]["text"],
        "humidity": data["current"]["humidity"],
        "timestamp": data["current"]["last_updated"]
    }
```

## Development

### Running Tests

```bash
# Test the agent directly
python langgraph_agent.py

# Test the API server
python fastapi_server.py
# Then visit http://localhost:8000/docs for interactive API documentation
```

### API Documentation

When the FastAPI server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Requirements

- Python 3.9+
- LangGraph 0.0.20+
- LangChain 0.1.0+
- FastAPI 0.104.0+
- Uvicorn 0.24.0+

## License

This is a demonstration implementation based on the provided architecture diagram.
