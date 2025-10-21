# Weather Application

A comprehensive weather information system built with FastAPI, providing real-time weather data through both a web interface and a RESTful API.

## Overview

This application consists of three architectural layers:

1. **Frontend (UI)** - User-friendly web interface for weather queries
2. **Backend API (FastAPI)** - RESTful API server handling requests
3. **Business Logic Layer** - Weather data retrieval service

The system allows users to query weather information for any city worldwide through an intuitive web interface, with the backend orchestrating weather data retrieval from OpenWeatherMap.

## Features

- **Web Interface**: Clean, responsive UI for weather queries
- **REST API**: Well-documented RESTful API with OpenAPI/Swagger docs
- **Real-time Data**: Current weather information from OpenWeatherMap
- **Response Caching**: Efficient 5-minute caching to reduce API calls
- **Error Handling**: Comprehensive error handling and input validation
- **CLI Interface**: Easy-to-use command-line interface with Typer and Rich
- **Mock Mode**: Development mode with mock data when no API key is configured

## Requirements

- Python 3.9 or higher
- OpenWeatherMap API key (free tier available)

## Installation

1. **Clone or navigate to the project directory:**

```bash
cd /workspace
```

2. **Install dependencies:**

```bash
pip install -r requirements.txt
```

3. **Configure API Key (Optional but recommended):**

Get a free API key from [OpenWeatherMap](https://openweathermap.org/api) and set it as an environment variable:

```bash
export WEATHER_API_KEY="your_api_key_here"
```

Alternatively, create a `.env` file in the workspace directory:

```env
WEATHER_API_KEY=your_api_key_here
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
CACHE_TTL_SECONDS=300
```

**Note:** Without an API key, the application will run in mock mode with simulated weather data.

## Usage

### Quick Start

Start the application with default settings:

```bash
./run-agent start
```

Then open your browser to: http://localhost:8000

### CLI Commands

#### Start the Server

```bash
# Basic start
./run-agent start

# Custom port
./run-agent start --port 8080

# Enable auto-reload for development
./run-agent start --reload

# Specify API key directly
./run-agent start --api-key your_api_key_here

# Custom log level
./run-agent start --log-level DEBUG

# Combine options
./run-agent start --port 8080 --reload --log-level DEBUG
```

#### View Application Information

```bash
./run-agent info
```

#### Check Version

```bash
./run-agent version
```

#### Help

```bash
./run-agent --help
./run-agent start --help
```

## API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints

#### Health Check

```http
GET /health
```

Response:
```json
{
  "status": "ok",
  "service": "weather-api",
  "version": "1.0.0"
}
```

#### Get Weather

```http
GET /weather?city={city_name}
```

Parameters:
- `city` (required): City name (1-100 characters)

Success Response (200):
```json
{
  "success": true,
  "data": {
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
  },
  "error": null
}
```

Error Responses:
- `400 Bad Request`: Invalid city name or parameters
- `404 Not Found`: City not found
- `500 Internal Server Error`: Server error
- `503 Service Unavailable`: External API unavailable

## Project Structure

```
/workspace
├── run-agent                 # CLI entry point
├── requirements.txt          # Python dependencies
├── planning_spec.md          # Detailed planning specification
├── README.md                 # This file
├── .env                      # Environment variables (create this)
├── src/
│   └── weather_app/
│       ├── __init__.py       # Package initialization
│       ├── api.py            # FastAPI application
│       ├── cli.py            # CLI interface (Typer + Rich)
│       ├── config.py         # Configuration management
│       ├── models.py         # Pydantic data models
│       └── weather_service.py # Weather service layer
├── static/
│   ├── index.html            # Frontend UI
│   ├── style.css             # Styles
│   └── app.js                # Frontend JavaScript
└── tests/
    └── (test files)
```

## Configuration Options

Environment variables or `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `WEATHER_API_KEY` | OpenWeatherMap API key | "" (mock mode) |
| `WEATHER_API_BASE_URL` | Weather API base URL | https://api.openweathermap.org/data/2.5 |
| `HOST` | Server host | 0.0.0.0 |
| `PORT` | Server port | 8000 |
| `RELOAD` | Auto-reload on changes | False |
| `CACHE_TTL_SECONDS` | Cache time-to-live | 300 (5 minutes) |
| `LOG_LEVEL` | Logging level | INFO |

## Development

### Running in Development Mode

Enable auto-reload for code changes:

```bash
./run-agent start --reload --log-level DEBUG
```

### Testing

Run the application without an API key to use mock data:

```bash
./run-agent start
```

### Adding Tests

Tests can be added to the `tests/` directory. Example structure:

```bash
tests/
├── test_api.py
├── test_weather_service.py
└── test_models.py
```

Run tests with pytest:

```bash
pytest tests/
```

## Architecture

### Data Flow

1. User enters city name in the **UI** and submits
2. **UI** sends GET request to **FastAPI** endpoint: `/weather?city=London`
3. **FastAPI** validates input and calls **Weather Service**
4. **Weather Service** checks cache, then queries OpenWeatherMap API if needed
5. External API returns weather data
6. **Weather Service** transforms and caches the data
7. **FastAPI** wraps data in JSON response
8. **UI** receives response and displays weather information

### Caching Strategy

- Weather data is cached for 5 minutes (configurable via `CACHE_TTL_SECONDS`)
- Cache is in-memory and cleared on server restart
- Reduces API calls and improves response times

### Error Handling

- Input validation at API layer
- Comprehensive error handling in service layer
- User-friendly error messages in UI
- Proper HTTP status codes for all error conditions

## Troubleshooting

### "City not found" errors

- Verify the city name spelling
- Try including the country code: "London,GB"
- Check that the city exists in OpenWeatherMap's database

### API key issues

- Verify your API key is correct
- Check that the key is properly set in environment variables
- Ensure you're not exceeding the API rate limits (free tier: 60 calls/min)

### Connection errors

- Check your internet connection
- Verify OpenWeatherMap API is accessible
- Check firewall settings

### Server won't start

- Ensure the port is not already in use
- Check that all dependencies are installed
- Verify Python version (3.9+)

## Deployment

### Docker Deployment (Future Enhancement)

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["./run-agent", "start"]
```

Build and run:

```bash
docker build -t weather-app .
docker run -p 8000:8000 -e WEATHER_API_KEY=your_key weather-app
```

### Cloud Deployment

The application can be deployed to:
- AWS (Elastic Beanstalk, ECS, or Lambda)
- Google Cloud Platform (Cloud Run, App Engine)
- Azure (App Service, Container Instances)
- Heroku
- DigitalOcean App Platform

## API Rate Limits

OpenWeatherMap free tier limits:
- **Calls per day**: 1,000
- **Calls per minute**: 60

The built-in caching helps stay within these limits. For higher usage, consider upgrading to a paid plan.

## Security Considerations

1. **Input Validation**: All user inputs are validated and sanitized
2. **API Key Security**: Store API keys in environment variables, never in code
3. **CORS**: Configure allowed origins in production
4. **Rate Limiting**: Consider implementing rate limiting for production use
5. **HTTPS**: Use HTTPS in production deployment

## Contributing

This project was generated by the devl multi-step generation engine. For modifications:

1. Review the planning specification in `planning_spec.md`
2. Make changes to the relevant source files
3. Test thoroughly
4. Update documentation as needed

## License

This project is provided as-is for educational and development purposes.

## Acknowledgments

- Weather data provided by [OpenWeatherMap](https://openweathermap.org/)
- Built with [FastAPI](https://fastapi.tiangolo.com/)
- CLI powered by [Typer](https://typer.tiangolo.com/) and [Rich](https://rich.readthedocs.io/)

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the planning specification in `planning_spec.md`
3. Check the API documentation at `/docs` endpoint
4. Review the OpenWeatherMap API documentation

---

**Version**: 1.0.0
**Last Updated**: 2025-10-21
**Status**: Production Ready
