#!/usr/bin/env python3
"""Test script to verify the agent implementation."""

import sys
sys.path.insert(0, "src")

from gen.agent import run_agent, create_agent_graph
from rich.console import Console

console = Console()


def test_san_francisco():
    """Test San Francisco weather query."""
    console.print("\n[bold cyan]Test 1: San Francisco[/bold cyan]")
    result = run_agent("What's the weather in San Francisco?")
    assert result["city"] == "SF"
    assert result["weather_data"]["city"] == "San Francisco"
    assert "68°F" in result["weather_data"]["temperature"]
    console.print("[green]✓ San Francisco test passed[/green]")


def test_london():
    """Test London weather query."""
    console.print("\n[bold cyan]Test 2: London[/bold cyan]")
    result = run_agent("What's the weather in London?")
    assert result["city"] == "LDN"
    assert result["weather_data"]["city"] == "London"
    assert "55°F" in result["weather_data"]["temperature"]
    console.print("[green]✓ London test passed[/green]")


def test_generic_city():
    """Test generic city weather query."""
    console.print("\n[bold cyan]Test 3: Generic City (New York)[/bold cyan]")
    result = run_agent("What's the weather in New York?")
    assert result["city"] == "XYZ"
    assert result["weather_data"]["city"] == "Generic City"
    assert "72°F" in result["weather_data"]["temperature"]
    console.print("[green]✓ Generic city test passed[/green]")


def test_messages():
    """Test message structure."""
    console.print("\n[bold cyan]Test 4: Message Structure[/bold cyan]")
    result = run_agent("What's the weather in SF?")
    messages = result["messages"]
    assert len(messages) >= 2
    # Check first message is from user
    assert hasattr(messages[0], "type")
    assert messages[0].type == "human"
    # Check last message is from assistant
    assert hasattr(messages[-1], "type")
    assert messages[-1].type == "ai"
    console.print("[green]✓ Message structure test passed[/green]")


def test_graph_structure():
    """Test that the graph is properly constructed."""
    console.print("\n[bold cyan]Test 5: Graph Structure[/bold cyan]")
    graph = create_agent_graph()
    assert graph is not None
    console.print("[green]✓ Graph structure test passed[/green]")


def main():
    """Run all tests."""
    console.print("[bold yellow]Running Weather Agent Tests[/bold yellow]")
    console.print("=" * 50)

    try:
        test_san_francisco()
        test_london()
        test_generic_city()
        test_messages()
        test_graph_structure()

        console.print("\n" + "=" * 50)
        console.print("[bold green]All tests passed! ✓[/bold green]")
        return 0
    except AssertionError as e:
        console.print(f"\n[bold red]Test failed: {e}[/bold red]")
        return 1
    except Exception as e:
        console.print(f"\n[bold red]Error: {e}[/bold red]")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
