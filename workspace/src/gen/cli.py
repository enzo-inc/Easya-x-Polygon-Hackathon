"""CLI interface for the LangGraph agent."""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown
from gen.agent import run_agent

app = typer.Typer(help="LangGraph Weather Agent CLI")
console = Console()


@app.command()
def chat(
    message: str = typer.Option(
        None,
        "--message",
        "-m",
        help="Single message to send to the agent"
    ),
    interactive: bool = typer.Option(
        False,
        "--interactive",
        "-i",
        help="Start an interactive chat session"
    )
):
    """
    Interact with the LangGraph weather agent.

    Examples:
        run-agent -m "What's the weather in San Francisco?"
        run-agent --interactive
    """
    console.print(
        Panel.fit(
            "[bold blue]LangGraph Weather Agent[/bold blue]\n"
            "Powered by Claude and LangGraph",
            border_style="blue"
        )
    )

    if interactive:
        # Interactive mode
        console.print("\n[yellow]Starting interactive mode. Type 'exit' or 'quit' to end.[/yellow]\n")

        while True:
            try:
                user_input = Prompt.ask("\n[bold green]You[/bold green]")

                if user_input.lower() in ["exit", "quit", "q"]:
                    console.print("\n[yellow]Goodbye![/yellow]")
                    break

                if not user_input.strip():
                    continue

                # Show thinking indicator
                with console.status("[bold yellow]Agent is thinking...", spinner="dots"):
                    response = run_agent(user_input)

                # Display response
                console.print(Panel(
                    Markdown(response),
                    title="[bold blue]Agent[/bold blue]",
                    border_style="blue"
                ))

            except KeyboardInterrupt:
                console.print("\n\n[yellow]Goodbye![/yellow]")
                break
            except Exception as e:
                console.print(f"\n[bold red]Error:[/bold red] {str(e)}")

    elif message:
        # Single message mode
        try:
            with console.status("[bold yellow]Agent is thinking...", spinner="dots"):
                response = run_agent(message)

            console.print(Panel(
                Markdown(response),
                title="[bold blue]Agent Response[/bold blue]",
                border_style="blue"
            ))

        except Exception as e:
            console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
            raise typer.Exit(code=1)

    else:
        # No options provided, show help
        console.print("[yellow]Please provide either --message or --interactive flag[/yellow]\n")
        console.print("Examples:")
        console.print("  run-agent -m \"What's the weather in San Francisco?\"")
        console.print("  run-agent --interactive")
        raise typer.Exit(code=1)


@app.command()
def version():
    """Show the version information."""
    console.print("[bold blue]LangGraph Weather Agent v0.1.0[/bold blue]")


def main():
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
