"""CLI entry point for the weather application using Typer and Rich."""

import sys
import logging
from typing import Optional
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
from rich.progress import Progress, SpinnerColumn, TextColumn
import uvicorn

from .config import settings


app = typer.Typer(
    name="weather-app",
    help="Weather Application - Get current weather information for any city",
    add_completion=False
)

console = Console()


@app.command()
def start(
    host: str = typer.Option(
        None,
        "--host",
        "-h",
        help="Host to bind the server to"
    ),
    port: int = typer.Option(
        None,
        "--port",
        "-p",
        help="Port to bind the server to"
    ),
    reload: bool = typer.Option(
        False,
        "--reload",
        "-r",
        help="Enable auto-reload for development"
    ),
    api_key: Optional[str] = typer.Option(
        None,
        "--api-key",
        "-k",
        help="OpenWeatherMap API key (or set WEATHER_API_KEY env var)"
    ),
    log_level: str = typer.Option(
        None,
        "--log-level",
        "-l",
        help="Logging level (DEBUG, INFO, WARNING, ERROR)"
    )
):
    """
    Start the Weather Application server.

    This command launches the FastAPI backend server and serves the web UI.
    The application provides weather information through both a web interface
    and a REST API.

    Examples:

        # Start with default settings
        $ run-agent start

        # Start on custom port with reload enabled
        $ run-agent start --port 8080 --reload

        # Start with API key
        $ run-agent start --api-key your_api_key_here

    Environment Variables:
        WEATHER_API_KEY: OpenWeatherMap API key
        HOST: Server host (default: 0.0.0.0)
        PORT: Server port (default: 8000)
        LOG_LEVEL: Logging level (default: INFO)
    """
    # Override settings if provided
    if host:
        settings.host = host
    if port:
        settings.port = port
    if reload:
        settings.reload = reload
    if api_key:
        settings.weather_api_key = api_key
    if log_level:
        settings.log_level = log_level

    # Display startup information
    console.print()
    console.print(
        Panel.fit(
            "[bold cyan]Weather Application[/bold cyan]\n"
            "[dim]RESTful API for weather information[/dim]",
            border_style="cyan"
        )
    )
    console.print()

    # Create configuration table
    config_table = Table(show_header=False, box=box.ROUNDED, border_style="blue")
    config_table.add_column("Setting", style="cyan")
    config_table.add_column("Value", style="yellow")

    config_table.add_row("Host", settings.host)
    config_table.add_row("Port", str(settings.port))
    config_table.add_row("Reload", "Enabled" if settings.reload else "Disabled")
    config_table.add_row("API Key", "Configured" if settings.weather_api_key else "Not configured (using mock data)")
    config_table.add_row("Log Level", settings.log_level)

    console.print(Panel(config_table, title="[bold]Configuration[/bold]", border_style="blue"))
    console.print()

    if not settings.weather_api_key:
        console.print(
            Panel(
                "[yellow]Warning:[/yellow] No API key configured. The application will return mock weather data.\n\n"
                "To use real weather data:\n"
                "1. Get a free API key from https://openweathermap.org/api\n"
                "2. Set the WEATHER_API_KEY environment variable, or\n"
                "3. Use the --api-key option when starting the server",
                title="[bold yellow]API Key Not Configured[/bold yellow]",
                border_style="yellow"
            )
        )
        console.print()

    # Display access information
    console.print("[bold green]Server starting...[/bold green]")
    console.print()
    console.print(f"[bold]Web UI:[/bold]     http://{settings.host}:{settings.port}/")
    console.print(f"[bold]API Docs:[/bold]   http://{settings.host}:{settings.port}/docs")
    console.print(f"[bold]Health:[/bold]     http://{settings.host}:{settings.port}/health")
    console.print()
    console.print("[dim]Press CTRL+C to stop the server[/dim]")
    console.print()

    # Configure logging
    log_config = uvicorn.config.LOGGING_CONFIG
    log_config["formatters"]["default"]["fmt"] = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_config["formatters"]["access"]["fmt"] = '%(asctime)s - %(levelname)s - %(client_addr)s - "%(request_line)s" %(status_code)s'

    # Start the server
    try:
        uvicorn.run(
            "weather_app.api:app",
            host=settings.host,
            port=settings.port,
            reload=settings.reload,
            log_level=settings.log_level.lower(),
            log_config=log_config
        )
    except KeyboardInterrupt:
        console.print()
        console.print("[yellow]Server stopped by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print()
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        sys.exit(1)


@app.command()
def info():
    """
    Display information about the Weather Application.

    Shows version, features, and usage instructions.
    """
    console.print()
    console.print(
        Panel.fit(
            "[bold cyan]Weather Application v1.0.0[/bold cyan]\n"
            "[dim]A comprehensive weather information system[/dim]",
            border_style="cyan"
        )
    )
    console.print()

    features = Table(show_header=False, box=box.SIMPLE, border_style="blue")
    features.add_column("Feature", style="cyan")
    features.add_column("Description", style="white")

    features.add_row("Web Interface", "User-friendly UI for weather queries")
    features.add_row("REST API", "RESTful API with OpenAPI documentation")
    features.add_row("Real-time Data", "Current weather from OpenWeatherMap")
    features.add_row("Response Caching", "Efficient caching to reduce API calls")
    features.add_row("Error Handling", "Comprehensive error handling and validation")

    console.print(Panel(features, title="[bold]Features[/bold]", border_style="blue"))
    console.print()

    console.print("[bold cyan]Quick Start:[/bold cyan]")
    console.print("  1. Get an API key from https://openweathermap.org/api")
    console.print("  2. Set the WEATHER_API_KEY environment variable")
    console.print("  3. Run: [yellow]run-agent start[/yellow]")
    console.print("  4. Open http://localhost:8000 in your browser")
    console.print()


@app.command()
def version():
    """Display the application version."""
    console.print("[cyan]Weather Application[/cyan] version [yellow]1.0.0[/yellow]")


def main():
    """Main entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
