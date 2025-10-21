# Quick Start Guide

## Get Started in 3 Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Application

```bash
./run-agent start
```

The application will start in mock mode (simulated weather data).

### 3. Open Your Browser

Navigate to: **http://localhost:8000**

---

## Using Real Weather Data

To use real weather data from OpenWeatherMap:

1. Get a free API key from: https://openweathermap.org/api
2. Set the environment variable:
   ```bash
   export WEATHER_API_KEY="your_api_key_here"
   ```
3. Start the application:
   ```bash
   ./run-agent start
   ```

---

## CLI Commands

```bash
# Start with custom options
./run-agent start --port 8080 --reload

# View application information
./run-agent info

# Check version
./run-agent version

# Get help
./run-agent --help
```

---

## API Endpoints

Once running, access:

- **Web UI**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Weather Query**: http://localhost:8000/weather?city=London

---

## Troubleshooting

**Port already in use?**
```bash
./run-agent start --port 8080
```

**Need debug logs?**
```bash
./run-agent start --log-level DEBUG
```

**Want auto-reload for development?**
```bash
./run-agent start --reload
```

---

For more detailed information, see [README.md](README.md)
