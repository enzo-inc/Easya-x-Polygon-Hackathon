"""CLI interface for the weather agent using Typer and Rich."""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
from typing import Optional

from gen.agent import run_agent

app = typer.Typer(
    name="weather-agent",
    help="LangGraph Weather Agent - Get weather information for cities",
    add_completion=False,
    no_args_is_help=True,
)

console = Console()


@app.command(name="query")
def query_command(
    city: str = typer.Argument(
        ...,
        help="City to get weather for (e.g., 'San Francisco', 'London', 'XYZ')"
    ),
):
    """
    Query weather information for a city.

    Examples:
        run-agent query "San Francisco"
        run-agent query London
    """
    _process_query(f"What's the weather in {city}?")


@app.command(name="interactive")
def interactive_command():
    """
    Run in interactive mode.

    Example:
        run-agent interactive
    """
    console.print("\n[bold cyan]Weather Agent - Interactive Mode[/bold cyan]")
    console.print("Type 'exit' or 'quit' to stop\n")

    while True:
        try:
            query_text = console.input("[bold green]Enter city:[/bold green] ")

            if query_text.lower() in ["exit", "quit", "q"]:
                console.print("\n[yellow]Goodbye![/yellow]")
                break

            if not query_text.strip():
                console.print("[red]Please enter a city name[/red]")
                continue

            _process_query(f"What's the weather in {query_text}?")
            console.print()

        except KeyboardInterrupt:
            console.print("\n[yellow]Goodbye![/yellow]")
            break


def _process_query(query_text: str):
    """Process a weather query and display results."""
    console.print(f"\n[bold]Query:[/bold] {query_text}")

    with console.status("[bold yellow]Fetching weather data...", spinner="dots"):
        result = run_agent(query_text)

    # Display the state flow
    console.print("\n[bold cyan]Agent Execution Flow:[/bold cyan]")
    console.print(f"  City: [green]{result.get('city', 'N/A').upper()}[/green]")

    # Display weather data
    weather_data = result.get("weather_data", {})
    if weather_data:
        table = Table(title="Weather Information", show_header=True, header_style="bold magenta")
        table.add_column("Field", style="cyan", width=15)
        table.add_column("Value", style="green")

        table.add_row("City", weather_data.get("city", "N/A"))
        table.add_row("Temperature", f"{weather_data.get('temperature', 'N/A')}°F")
        table.add_row("Condition", weather_data.get("condition", "N/A"))
        table.add_row("Humidity", f"{weather_data.get('humidity', 'N/A')}%")

        console.print()
        console.print(table)

    # Display conversation history
    messages = result.get("messages", [])
    if messages and len(messages) > 1:
        console.print("\n[bold cyan]Agent Response:[/bold cyan]")
        for msg in messages[1:]:  # Skip the initial user message
            # Handle LangChain message objects
            if hasattr(msg, 'type') and msg.type == "ai":
                content = msg.content if hasattr(msg, 'content') else str(msg)
                console.print(Panel(content, border_style="green", padding=(1, 2)))
            elif isinstance(msg, dict) and msg.get("role") == "assistant":
                content = msg.get("content", "")
                console.print(Panel(content, border_style="green", padding=(1, 2)))


@app.command()
def info():
    """Display information about the agent."""
    console.print(Panel.fit(
        "[bold cyan]Weather Agent Information[/bold cyan]\n\n"
        "This LangGraph agent fetches weather information for various cities.\n\n"
        "[bold]Supported Cities:[/bold]\n"
        "  • San Francisco (SF)\n"
        "  • London (LDN)\n"
        "  • XYZ (Generic City)\n\n"
        "[bold]Architecture:[/bold]\n"
        "  UI → FastAPI → Weather Nodes (SF/LDN/XYZ)\n\n"
        "[bold]Usage:[/bold]\n"
        "  run-agent query <city>     # Query specific city\n"
        "  run-agent interactive      # Interactive mode\n"
        "  run-agent info             # Show this information",
        border_style="blue",
        padding=(1, 2)
    ))


def main():
    """Main entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
