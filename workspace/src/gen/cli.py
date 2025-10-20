"""
CLI Interface for the LangGraph Agent
Using Typer and Rich for a beautiful command-line experience
"""
import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt
from rich.table import Table
from typing import Optional
import time

from gen.agent import run_agent

app = typer.Typer(
    name="agent",
    help="LangGraph Weather Agent - Get weather information through an AI agent workflow",
    add_completion=False
)

console = Console()


@app.command()
def run(
    query: Optional[str] = typer.Option(
        None,
        "--query",
        "-q",
        help="Weather query to process"
    ),
    interactive: bool = typer.Option(
        False,
        "--interactive",
        "-i",
        help="Run in interactive mode"
    )
):
    """
    Run the LangGraph agent to get weather information.

    The agent follows this workflow:
    1. Get Weather in SF - Process the weather request
    2. FASTAPI - Call the weather API
    3. UI - Display formatted results
    """
    # Display welcome banner
    console.print(Panel.fit(
        "[bold cyan]🤖 LangGraph Weather Agent[/bold cyan]\n"
        "[dim]A workflow-based AI agent for weather information[/dim]",
        border_style="cyan"
    ))
    console.print()

    if interactive:
        # Interactive mode
        run_interactive_mode()
    else:
        # Single query mode
        if query is None:
            query = "Get weather in San Francisco"

        execute_agent(query)


def run_interactive_mode():
    """Run the agent in interactive mode"""
    console.print("[bold green]Interactive Mode[/bold green]")
    console.print("Type 'exit' or 'quit' to stop\n")

    while True:
        query = Prompt.ask("[bold cyan]Enter your weather query[/bold cyan]")

        if query.lower() in ["exit", "quit", "q"]:
            console.print("\n[bold yellow]👋 Goodbye![/bold yellow]")
            break

        execute_agent(query)
        console.print()


def execute_agent(query: str):
    """Execute the agent with progress indication"""
    console.print(f"[bold]Query:[/bold] {query}\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True
    ) as progress:
        task = progress.add_task("Running agent workflow...", total=None)

        # Run the agent
        try:
            result = run_agent(query)
            progress.update(task, completed=True)

            # Display success message
            console.print("\n[bold green]✓[/bold green] Agent workflow completed successfully!")

        except Exception as e:
            progress.update(task, completed=True)
            console.print(f"\n[bold red]✗ Error:[/bold red] {str(e)}")


@app.command()
def info():
    """Display information about the agent workflow"""
    console.print(Panel.fit(
        "[bold cyan]LangGraph Agent Workflow[/bold cyan]\n\n"
        "This agent implements a simple weather information workflow:\n\n"
        "[yellow]1. Get Weather in SF[/yellow]\n"
        "   └─ Processes the user's weather request\n\n"
        "[yellow]2. FASTAPI[/yellow]\n"
        "   └─ Calls the weather API to fetch data\n\n"
        "[yellow]3. UI[/yellow]\n"
        "   └─ Formats and displays the results\n\n"
        "[dim]The workflow is implemented using LangGraph's StateGraph[/dim]",
        title="Workflow Diagram",
        border_style="cyan"
    ))


@app.command()
def version():
    """Display version information"""
    table = Table(show_header=False, box=None)
    table.add_column(style="cyan")
    table.add_column()

    table.add_row("Package", "gen")
    table.add_row("Version", "0.1.0")
    table.add_row("Framework", "LangGraph + Anthropic")
    table.add_row("CLI", "Typer + Rich")

    console.print(Panel(table, title="Version Info", border_style="cyan"))


def main():
    """Main entry point for the CLI"""
    app()


if __name__ == "__main__":
    main()
