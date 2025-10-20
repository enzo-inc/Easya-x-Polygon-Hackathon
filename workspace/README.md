# LangGraph Weather Agent

A CLI-based weather agent powered by LangGraph and Claude, implementing the agent diagram from the specification.

## Features

- **Weather Query Tool**: Get current weather information for various cities
- **LangGraph Integration**: Implements a state graph with tool calling
- **CLI Interface**: Rich terminal interface using Typer and Rich
- **Interactive Mode**: Chat with the agent in real-time
- **Single Query Mode**: Get quick answers with a single command

## Installation

The project is already installed in the workspace. To reinstall:

```bash
uv pip install -e .
```

## Usage

### Single Query Mode

Ask the agent a question directly:

```bash
run-agent chat -m "What's the weather in San Francisco?"
```

Or with shorthand:

```bash
run-agent chat -m "What's the weather in SF?"
```

### Interactive Mode

Start an interactive chat session:

```bash
run-agent chat --interactive
```

or

```bash
run-agent chat -i
```

Type your questions and the agent will respond. Type `exit`, `quit`, or `q` to end the session.

### Version Information

Check the version:

```bash
run-agent version
```

### Help

View available commands:

```bash
run-agent --help
run-agent chat --help
```

## Architecture

The agent implements the following LangGraph structure:

```
┌─────────┐
│  START  │
└────┬────┘
     │
     v
┌─────────┐
│  agent  │ ◄─────────┐
└────┬────┘           │
     │                │
     v                │
  Should           ┌──┴───┐
 Continue?         │tools │
     │             └──────┘
     v
  ┌─────┐
  │ END │
  └─────┘
```

### Components

- **Agent Node**: Calls Claude with tool definitions
- **Tools Node**: Executes the weather tool when requested
- **State**: Maintains conversation history using message passing
- **Conditional Edge**: Determines whether to call tools or end

### Tools

- `get_weather(location: str)`: Returns weather information for a given location

## Implementation Details

- **LLM**: Claude 3.5 Sonnet (claude-3-5-sonnet-20241022)
- **Framework**: LangGraph for agent orchestration
- **CLI**: Typer for command-line interface
- **UI**: Rich for beautiful terminal output
- **Message Handling**: LangChain message types for proper serialization

## Environment Variables

- `ANTHROPIC_API_KEY`: Required for Claude API access

## Testing

Run the test suite:

```bash
/workspace/.venv/bin/python test_agent.py
```

## Project Structure

```
workspace/
├── src/
│   └── gen/
│       ├── __init__.py      # Package exports
│       ├── agent.py         # LangGraph agent implementation
│       └── cli.py           # Typer CLI interface
├── test_agent.py            # Test script
├── pyproject.toml           # Project configuration
└── README.md                # This file
```

## Example Outputs

```
$ run-agent chat -m "What's the weather in San Francisco?"
╭─────────────────────────────────╮
│ LangGraph Weather Agent         │
│ Powered by Claude and LangGraph │
╰─────────────────────────────────╯
╭─ Agent Response ─╮
│ According to the current weather report, it's sunny and 72°F in San Francisco, CA. │
╰──────────────────╯
```

## Development

To modify the agent:

1. Edit `src/gen/agent.py` for agent logic
2. Edit `src/gen/cli.py` for CLI interface
3. Reinstall: `uv pip install -e .`
4. Test: `run-agent chat -m "your test query"`

## License

Auto-generated project by DEVL.
