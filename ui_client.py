"""
Simple CLI UI Client for Weather Agent
Provides a command-line interface to interact with the FastAPI backend
"""

import requests
import json
from typing import Optional
import sys


class WeatherClient:
    """Client for interacting with the Weather Agent API"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the weather client

        Args:
            base_url: Base URL of the FastAPI server
        """
        self.base_url = base_url

    def get_weather(self, query: str, cities: Optional[list] = None) -> dict:
        """
        Get weather information

        Args:
            query: Natural language query
            cities: Optional list of city codes

        Returns:
            Weather response data
        """
        try:
            url = f"{self.base_url}/weather"
            payload = {"query": query}
            if cities:
                payload["cities"] = cities

            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def get_weather_by_city(self, city_code: str) -> dict:
        """
        Get weather for a specific city

        Args:
            city_code: City code (sf, ldn, xyz)

        Returns:
            Weather data for the city
        """
        try:
            url = f"{self.base_url}/weather/city/{city_code}"
            response = requests.get(url)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def list_cities(self) -> dict:
        """
        List all available cities

        Returns:
            List of available cities
        """
        try:
            url = f"{self.base_url}/cities"
            response = requests.get(url)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def health_check(self) -> dict:
        """
        Check if the API is healthy

        Returns:
            Health status
        """
        try:
            url = f"{self.base_url}/health"
            response = requests.get(url)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            return {"error": str(e)}


def print_banner():
    """Print the application banner"""
    print("=" * 60)
    print(" " * 15 + "WEATHER AGENT UI")
    print("=" * 60)
    print()


def print_menu():
    """Print the main menu"""
    print("\nOptions:")
    print("1. Get weather for all cities")
    print("2. Get weather for specific city")
    print("3. List available cities")
    print("4. Custom query")
    print("5. Health check")
    print("6. Exit")
    print()


def format_weather_display(data: dict):
    """
    Format and display weather data

    Args:
        data: Weather response data
    """
    if "error" in data:
        print(f"\nError: {data['error']}")
        return

    if "response" in data:
        print("\n" + "=" * 60)
        print(data["response"])
        print("=" * 60)
    elif "data" in data:
        city = data.get("city", "Unknown")
        weather_data = data["data"]
        print("\n" + "=" * 60)
        print(f"Weather for {city}:")
        print(f"  Temperature: {weather_data.get('temperature', 'N/A')}°F")
        print(f"  Condition: {weather_data.get('condition', 'N/A')}")
        print(f"  Humidity: {weather_data.get('humidity', 'N/A')}%")
        print(f"  Updated: {weather_data.get('timestamp', 'N/A')}")
        print("=" * 60)
    else:
        print(json.dumps(data, indent=2))


def main():
    """Main CLI loop"""
    # Initialize client
    client = WeatherClient()

    # Print banner
    print_banner()

    # Check API health
    print("Checking API health...")
    health = client.health_check()
    if "error" in health:
        print(f"Error: Cannot connect to API at http://localhost:8000")
        print(f"Details: {health['error']}")
        print("\nPlease ensure the FastAPI server is running.")
        print("Run: python fastapi_server.py")
        sys.exit(1)

    print(f"API Status: {health.get('status', 'unknown')}")

    # Main loop
    while True:
        print_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            # Get weather for all cities
            print("\nFetching weather for all cities...")
            result = client.get_weather("Get weather for all cities")
            format_weather_display(result)

        elif choice == "2":
            # Get weather for specific city
            print("\nAvailable cities: sf (San Francisco), ldn (London), xyz (XYZ)")
            city_code = input("Enter city code: ").strip().lower()
            if city_code in ["sf", "ldn", "xyz"]:
                print(f"\nFetching weather for {city_code.upper()}...")
                result = client.get_weather_by_city(city_code)
                format_weather_display(result)
            else:
                print("Invalid city code!")

        elif choice == "3":
            # List available cities
            print("\nFetching available cities...")
            result = client.list_cities()
            if "error" not in result:
                print("\nAvailable Cities:")
                for city in result.get("cities", []):
                    print(f"  - {city['name']} ({city['code']})")
            else:
                print(f"Error: {result['error']}")

        elif choice == "4":
            # Custom query
            query = input("\nEnter your weather query: ").strip()
            if query:
                print(f"\nProcessing query: {query}")
                result = client.get_weather(query)
                format_weather_display(result)
            else:
                print("Query cannot be empty!")

        elif choice == "5":
            # Health check
            print("\nChecking API health...")
            result = client.health_check()
            if "error" not in result:
                print(f"Status: {result.get('status', 'unknown')}")
                print(f"Service: {result.get('service', 'unknown')}")
            else:
                print(f"Error: {result['error']}")

        elif choice == "6":
            # Exit
            print("\nThank you for using Weather Agent UI!")
            print("Goodbye!")
            break

        else:
            print("\nInvalid choice! Please enter a number between 1 and 6.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)
