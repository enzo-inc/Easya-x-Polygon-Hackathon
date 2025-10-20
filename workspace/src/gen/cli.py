"""CLI for the LangGraph Agent"""

import os
import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
from rich.table import Table
from typing import Optional

from gen.agent import run_agent

app = typer.Typer(
    name="agent",
    help="LangGraph Agent CLI",
    add_completion=False
)
console = Console()


@app.command()
def run(
    task: str = typer.Argument(..., help="The task for the agent to accomplish"),
    api_key: Optional[str] = typer.Option(
        None,
        "--api-key",
        "-k",
        envvar="ANTHROPIC_API_KEY",
        help="Anthropic API key (can also be set via ANTHROPIC_API_KEY env var)"
    ),
    max_steps: int = typer.Option(
        5,
        "--max-steps",
        "-m",
        help="Maximum number of execution steps"
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Show detailed execution information"
    )
):
    """Run the agent on a task"""

    # Validate API key
    if not api_key:
        console.print("[red]Error: Anthropic API key is required[/red]")
        console.print("Set it via --api-key option or ANTHROPIC_API_KEY environment variable")
        raise typer.Exit(1)

    # Display task
    console.print(Panel.fit(
        f"[bold cyan]Task:[/bold cyan] {task}",
        title="🤖 LangGraph Agent",
        border_style="cyan"
    ))

    try:
        # Run agent with progress indicator
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_progress = progress.add_task(
                description="[cyan]Running agent...",
                total=None
            )

            result = run_agent(task, api_key, max_steps)

            progress.update(task_progress, completed=True)

        # Display results
        console.print("\n[bold green]✓ Agent execution complete![/bold green]\n")

        if verbose:
            # Show detailed messages
            console.print(Panel.fit(
                "[bold]Execution History[/bold]",
                border_style="blue"
            ))

            for i, msg in enumerate(result.get("messages", []), 1):
                content = msg.get("content", "")
                role = msg.get("role", "unknown")

                console.print(f"\n[bold cyan]Message {i} ({role}):[/bold cyan]")
                console.print(Markdown(content))

        # Show final result
        console.print(Panel(
            Markdown(result.get("result", "No result generated")),
            title="[bold green]Final Result[/bold green]",
            border_style="green"
        ))

        # Show statistics
        stats_table = Table(title="Execution Statistics")
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Value", style="yellow")

        stats_table.add_row("Total Steps", str(result.get("current_step", 0)))
        stats_table.add_row("Max Steps", str(result.get("max_steps", 0)))
        stats_table.add_row("Messages", str(len(result.get("messages", []))))

        console.print("\n")
        console.print(stats_table)

    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
        raise typer.Exit(1)


@app.command()
def info():
    """Display information about the agent"""

    info_text = """
    # LangGraph Agent

    This is a LangGraph-based agent that can accomplish complex tasks through:

    1. **Planning**: Creates a detailed plan for the task
    2. **Execution**: Executes each step of the plan
    3. **Review**: Reviews progress and determines if the task is complete

    ## Usage

    ```bash
    run-agent "Your task description here"
    ```

    ## Environment Variables

    - `ANTHROPIC_API_KEY`: Your Anthropic API key (required)

    ## Options

    - `--max-steps, -m`: Maximum number of execution steps (default: 5)
    - `--verbose, -v`: Show detailed execution information
    - `--api-key, -k`: Anthropic API key (overrides environment variable)
    """

    console.print(Markdown(info_text))


def main():
    """Main entry point for the CLI"""
    app()


if __name__ == "__main__":
    main()
