# LangGraph Agent CLI

A LangGraph-based agent system with a CLI interface built using Typer and Rich.

## Overview

This project implements an autonomous agent workflow using LangGraph that can accomplish complex tasks through a three-phase approach:

1. **Planning Phase**: The agent analyzes the task and creates a detailed step-by-step plan
2. **Execution Phase**: The agent executes each step of the plan iteratively
3. **Review Phase**: After each execution step, the agent reviews progress and determines whether the task is complete or requires additional steps

## Architecture

The agent is implemented as a state graph with the following nodes:

```
┌─────────┐     ┌──────────┐     ┌──────────┐
│ Planner │────▶│ Executor │────▶│ Reviewer │
└─────────┘     └──────────┘     └──────────┘
                      ▲                │
                      │                │
                      └────────────────┘
                    (continue loop)
```

### Components

- **`src/gen/agent.py`**: Core LangGraph agent implementation with state management
- **`src/gen/cli.py`**: CLI interface using Typer and Rich for beautiful terminal output
- **`run-agent`**: Main entry point script

## Installation

1. Ensure Python 3.12+ is installed
2. Dependencies are already installed in the virtual environment at `.venv/`
3. The script automatically uses the virtual environment

## Usage

### Basic Usage

```bash
./run-agent run "Your task description here"
```

### With API Key

```bash
./run-agent run "Analyze the benefits of renewable energy" --api-key YOUR_API_KEY
```

Or set the environment variable:

```bash
export ANTHROPIC_API_KEY=your_api_key_here
./run-agent run "Analyze the benefits of renewable energy"
```

### Advanced Options

```bash
# Limit maximum execution steps
./run-agent run "Complex task" --max-steps 10

# Enable verbose output to see execution history
./run-agent run "Research task" --verbose

# Combine options
./run-agent run "Detailed analysis" --max-steps 8 --verbose
```

### View Information

```bash
./run-agent info
```

### Help

```bash
./run-agent --help
./run-agent run --help
```

## CLI Features

- **Beautiful Output**: Uses Rich library for colored, formatted terminal output
- **Progress Indicators**: Shows spinner while agent is working
- **Structured Results**: Displays results in formatted panels and tables
- **Markdown Support**: Renders markdown content in the terminal
- **Statistics**: Shows execution metrics after completion
- **Verbose Mode**: Optionally displays full execution history

## Configuration

### Environment Variables

- `ANTHROPIC_API_KEY`: Your Anthropic API key (required)

### Command-Line Options

- `--api-key, -k`: Anthropic API key (overrides environment variable)
- `--max-steps, -m`: Maximum number of execution steps (default: 5)
- `--verbose, -v`: Show detailed execution information

## Examples

### Example 1: Simple Task

```bash
./run-agent run "What are the main causes of climate change?"
```

### Example 2: Research Task with Verbose Output

```bash
./run-agent run "Research the history of artificial intelligence" --verbose
```

### Example 3: Complex Task with Custom Step Limit

```bash
./run-agent run "Design a marketing strategy for a new product" --max-steps 10
```

## Agent State

The agent maintains the following state throughout execution:

- `messages`: History of all messages exchanged
- `task`: The original task description
- `plan`: The generated execution plan
- `current_step`: Current execution step number
- `max_steps`: Maximum allowed steps
- `result`: Current execution result
- `should_continue`: Whether to continue execution

## Error Handling

The CLI provides clear error messages for common issues:

- Missing API key
- Authentication errors
- API rate limits
- Network errors
- Invalid parameters

## Development

### Project Structure

```
.
├── src/
│   └── gen/
│       ├── __init__.py
│       ├── agent.py      # LangGraph agent implementation
│       └── cli.py        # Typer CLI implementation
├── run-agent             # Entry point script
├── pyproject.toml        # Project configuration
└── README.md             # This file
```

### Dependencies

- `langgraph`: State graph framework
- `anthropic`: Claude API client
- `typer`: CLI framework
- `rich`: Beautiful terminal output

## License

This project is part of the DEVL system.
