# LangGraph Weather Agent

A working CLI implementation of a LangGraph agent based on the provided architecture diagram. The agent provides weather information through an elegant command-line interface built with Typer and Rich.

## Architecture

The agent follows a graph-based workflow with three main nodes:

```
┌──────────┐      ┌────────────┐      ┌─────┐
│ FASTAPI  │ ───> │ Get Weather│ ───> │ UI  │
│  Node    │      │    Node    │      │Node │
└──────────┘      └────────────┘      └─────┘
```

1. **FASTAPI Node**: Entry point that processes user requests and determines the next action
2. **Get Weather Node**: Retrieves weather data for the specified city
3. **UI Node**: Formats and presents weather information in a beautiful, user-friendly format

## Features

- 🌤️ Weather information retrieval
- 🎨 Beautiful CLI interface with Rich
- 💬 Interactive and single-query modes
- 🔄 Graph-based workflow using LangGraph
- ⚡ Fast execution with uv

## Installation

### Prerequisites

- Python 3.12+
- uv (for package management)

### Setup

1. The project is already configured with all dependencies in `pyproject.toml`
2. Install dependencies:
   ```bash
   uv sync
   ```

## Usage

### Single Query Mode

Get weather information with a single command:

```bash
./run-agent "Get weather in San Francisco"
```

Or using uv:

```bash
uv run run-agent "Get weather in New York"
```

### Interactive Mode

Start an interactive session:

```bash
./run-agent --interactive
```

Then type your queries:
```
You: Get weather in SF
Agent: [Beautiful weather report]
You: exit
```

### Display Architecture Information

```bash
./run-agent --info
```

### Help

```bash
./run-agent --help
```

## Examples

```bash
# Single query
./run-agent "Get weather in SF"

# Interactive mode
./run-agent --interactive

# Different cities
./run-agent "Get weather in New York"
./run-agent "Get weather in London"

# Show architecture info
./run-agent --info
```

## Project Structure

```
/workspace/
├── src/
│   └── gen/
│       ├── __init__.py
│       ├── agent.py      # LangGraph agent implementation
│       └── cli.py        # Typer CLI interface
├── run-agent             # Executable entry point
├── pyproject.toml        # Project configuration
├── uv.lock              # Dependency lock file
└── README.md            # This file
```

## Dependencies

- **langgraph**: Graph-based agent orchestration
- **anthropic**: Claude AI integration
- **typer**: Modern CLI framework
- **rich**: Beautiful terminal formatting

## Development

The agent is structured with clear separation of concerns:

- **agent.py**: Contains the LangGraph workflow definition with nodes and edges
- **cli.py**: Provides the user-facing command-line interface
- **run-agent**: Executable script that can be run directly

### Running Tests

```bash
# Test single query
./run-agent "Get weather in SF"

# Test interactive mode
echo -e "Get weather in SF\nexit" | ./run-agent --interactive

# Test help
./run-agent --help
```

## How It Works

1. User provides a query (e.g., "Get weather in SF")
2. **FASTAPI Node** processes the query and extracts the city name
3. **Get Weather Node** retrieves weather data (simulated for demo)
4. **UI Node** formats the data into a beautiful terminal display
5. Result is shown to the user with emojis and formatted panels

## License

Automatically generated project by DEVL.
