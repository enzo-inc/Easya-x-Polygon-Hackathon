"""CLI for the weather agent using Typer and Rich."""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

from gen.agent import run_agent

app = typer.Typer(
    name="weather-agent",
    help="Weather Agent CLI - Get weather information for different cities",
    add_completion=False
)
console = Console()


@app.command()
def query(
    city: str = typer.Argument(
        ...,
        help="City name or query (e.g., 'San Francisco', 'London', or any city name)"
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Show detailed execution information"
    )
):
    """Query weather information for a city.

    Examples:
        run-agent query "San Francisco"
        run-agent query "London"
        run-agent query "New York"
    """
    query_text = f"What's the weather in {city}?"

    console.print(
        Panel(
            f"[bold cyan]Query:[/bold cyan] {query_text}",
            title="Weather Agent",
            border_style="cyan"
        )
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True
    ) as progress:
        task = progress.add_task("Processing query...", total=None)

        try:
            result = run_agent(query_text)
            progress.update(task, completed=True)
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {str(e)}")
            raise typer.Exit(code=1)

    # Display results
    console.print()
    console.print("[bold green]Results:[/bold green]")

    # Show weather data
    if result.get("weather_data"):
        weather = result["weather_data"]
        table = Table(title="Weather Information", show_header=True, header_style="bold magenta")
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="green")

        for key, value in weather.items():
            table.add_row(key.replace("_", " ").title(), str(value))

        console.print(table)

    # Show messages if verbose
    if verbose and result.get("messages"):
        console.print()
        console.print("[bold yellow]Message History:[/bold yellow]")
        for i, msg in enumerate(result["messages"], 1):
            # Handle both dict and message objects
            if hasattr(msg, "type"):
                role = msg.type
                content = msg.content if hasattr(msg, "content") else ""
                # Color code by role
                if role == "human":
                    console.print(f"  {i}. [cyan]User:[/cyan] {content}")
                elif role == "ai":
                    console.print(f"  {i}. [green]Assistant:[/green] {content}")
                else:
                    console.print(f"  {i}. [{role}] {content}")
            elif isinstance(msg, dict):
                role = msg.get("role", "unknown")
                content = msg.get("content", "")
                console.print(f"  {i}. [{role}] {content}")
            else:
                console.print(f"  {i}. {str(msg)}")

    console.print()
    console.print("[bold green]✓[/bold green] Query completed successfully!")


@app.command()
def interactive():
    """Start an interactive weather query session."""
    console.print(
        Panel(
            "[bold cyan]Weather Agent - Interactive Mode[/bold cyan]\n"
            "Type 'exit' or 'quit' to end the session",
            border_style="cyan"
        )
    )
    console.print()

    while True:
        try:
            query_input = console.input("[bold yellow]Enter city name:[/bold yellow] ")
            query_input = query_input.strip()

            if query_input.lower() in ["exit", "quit", "q"]:
                console.print("[bold green]Goodbye![/bold green]")
                break

            if not query_input:
                console.print("[yellow]Please enter a city name[/yellow]")
                continue

            query_text = f"What's the weather in {query_input}?"

            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
                transient=True
            ) as progress:
                task = progress.add_task("Processing...", total=None)
                result = run_agent(query_text)
                progress.update(task, completed=True)

            if result.get("weather_data"):
                weather = result["weather_data"]
                console.print()
                console.print(f"[bold green]Weather in {weather['city']}:[/bold green]")
                console.print(f"  Temperature: [cyan]{weather['temperature']}[/cyan]")
                console.print(f"  Condition: [cyan]{weather['condition']}[/cyan]")
                console.print(f"  Humidity: [cyan]{weather['humidity']}[/cyan]")

            console.print()

        except KeyboardInterrupt:
            console.print()
            console.print("[bold green]Goodbye![/bold green]")
            break
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {str(e)}")
            console.print()


@app.command()
def info():
    """Display information about the agent architecture."""
    console.print(
        Panel(
            "[bold cyan]Weather Agent Architecture[/bold cyan]\n\n"
            "[yellow]Nodes:[/yellow]\n"
            "  • UI - Entry point for user queries\n"
            "  • FastAPI - Router for weather tools\n"
            "  • GET WEATHER IN SF - San Francisco weather tool\n"
            "  • GET WEATHER IN LDN - London weather tool\n"
            "  • GET WEATHER IN XYZ - Generic city weather tool\n\n"
            "[yellow]Flow:[/yellow]\n"
            "  START → UI → FastAPI → [Weather Tool] → END\n\n"
            "[yellow]Technologies:[/yellow]\n"
            "  • LangGraph - Agent orchestration\n"
            "  • Typer - CLI framework\n"
            "  • Rich - Terminal formatting",
            title="Agent Information",
            border_style="cyan"
        )
    )


def main():
    """Main entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
