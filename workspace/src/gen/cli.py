"""
CLI Interface for the LangGraph Agent
Uses Typer and Rich for a beautiful command-line experience
"""
import typer
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich import print as rprint
from typing import Optional

from gen.agent import run_agent

app = typer.Typer(
    name="agent",
    help="LangGraph Weather Agent CLI",
    add_completion=False,
    invoke_without_command=True,
    no_args_is_help=True,
)

console = Console()


@app.callback(invoke_without_command=True)
def run(
    ctx: typer.Context,
    query: Optional[str] = typer.Argument(
        None,
        help="Query to send to the agent (e.g., 'Get weather in SF')"
    ),
    interactive: bool = typer.Option(
        False,
        "--interactive",
        "-i",
        help="Run in interactive mode"
    ),
    info_flag: bool = typer.Option(
        False,
        "--info",
        help="Display agent architecture information"
    )
):
    """
    Run the LangGraph agent with a query.

    Example:
        run-agent "Get weather in SF"
        run-agent --interactive
    """
    # Handle info flag
    if info_flag:
        info()
        raise typer.Exit()

    # If there's a subcommand, don't run the main logic
    if ctx.invoked_subcommand is not None:
        return
    console.print(
        Panel.fit(
            "[bold cyan]🤖 LangGraph Weather Agent[/bold cyan]",
            border_style="cyan"
        )
    )

    if interactive:
        console.print("\n[yellow]Interactive mode - type 'exit' or 'quit' to stop[/yellow]\n")

        while True:
            try:
                user_input = console.input("[bold green]You:[/bold green] ")

                if user_input.lower() in ["exit", "quit", "q"]:
                    console.print("\n[yellow]👋 Goodbye![/yellow]")
                    break

                if not user_input.strip():
                    continue

                # Run the agent
                with console.status("[bold cyan]Agent thinking...", spinner="dots"):
                    messages = run_agent(user_input)

                # Display results
                for msg in messages:
                    if msg["role"] == "assistant":
                        console.print(f"\n[bold cyan]Agent:[/bold cyan]")
                        console.print(Panel(msg["content"], border_style="cyan"))

            except KeyboardInterrupt:
                console.print("\n\n[yellow]👋 Goodbye![/yellow]")
                break
            except Exception as e:
                console.print(f"\n[bold red]Error:[/bold red] {str(e)}")

    else:
        if not query:
            console.print("[bold red]Error:[/bold red] Please provide a query or use --interactive mode")
            console.print("\nExample: [cyan]run-agent \"Get weather in SF\"[/cyan]")
            raise typer.Exit(1)

        # Run the agent with the query
        with console.status("[bold cyan]Agent thinking...", spinner="dots"):
            messages = run_agent(query)

        # Display results
        console.print(f"\n[bold green]Query:[/bold green] {query}\n")

        for msg in messages:
            if msg["role"] == "assistant":
                console.print(Panel(msg["content"], title="[bold cyan]Agent Response[/bold cyan]", border_style="cyan"))


@app.command()
def info():
    """
    Display information about the agent architecture.
    """
    info_text = """
    # LangGraph Weather Agent

    ## Architecture

    This agent follows a graph-based workflow with the following nodes:

    1. **FASTAPI Node**: Entry point that processes the user request
    2. **Get Weather Node**: Retrieves weather data for the specified city
    3. **UI Node**: Formats and presents the weather data to the user

    ## Usage Examples

    ```bash
    # Run a single query
    run-agent "Get weather in San Francisco"

    # Interactive mode
    run-agent --interactive

    # Show this info
    run-agent info
    ```

    ## Supported Queries

    - "Get weather in SF"
    - "Get weather in San Francisco"
    - "What's the weather in New York?"
    """

    console.print(Panel(Markdown(info_text), title="[bold cyan]Agent Information[/bold cyan]", border_style="cyan"))


def main():
    """Entry point for the CLI"""
    app()


if __name__ == "__main__":
    main()
