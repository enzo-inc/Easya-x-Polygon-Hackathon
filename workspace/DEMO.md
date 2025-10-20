# LangGraph Agent CLI Demo

## Quick Start Demo

This document provides example commands to demonstrate the agent's capabilities.

## Prerequisites

```bash
# Set your Anthropic API key
export ANTHROPIC_API_KEY=your_actual_api_key_here
```

## Basic Commands

### 1. View Help

```bash
./run-agent --help
```

Expected output: Main CLI help with available commands

### 2. View Agent Info

```bash
./run-agent info
```

Expected output: Detailed information about the agent architecture and usage

### 3. View Run Command Options

```bash
./run-agent run --help
```

Expected output: Help for the run command with all options

## Example Tasks

### Simple Task

```bash
./run-agent run "What are the three main branches of government?"
```

This will:
1. Create a plan to answer the question
2. Execute the research
3. Review and provide the answer
4. Display formatted results

### Research Task

```bash
./run-agent run "Research the benefits of solar energy"
```

This will:
1. Plan the research approach
2. Execute multiple research steps
3. Compile findings
4. Present comprehensive results

### Complex Task with Verbose Output

```bash
./run-agent run "Design a simple marketing strategy for a coffee shop" --verbose
```

This will:
1. Show all execution steps
2. Display the plan
3. Show each execution result
4. Display review decisions
5. Present final strategy

### Task with Custom Step Limit

```bash
./run-agent run "Analyze the impact of remote work" --max-steps 8
```

This allows up to 8 execution steps instead of the default 5.

### Task with API Key Override

```bash
./run-agent run "Explain blockchain" --api-key your_specific_key_here
```

This uses a specific API key instead of the environment variable.

## Expected Output Format

### Standard Output

```
╭─────────── 🤖 LangGraph Agent ───────────╮
│ Task: [Your task description]            │
╰──────────────────────────────────────────╯

⠹ Running agent...

✓ Agent execution complete!

╭───────────── Final Result ──────────────╮
│ [Agent's response to your task]         │
│                                          │
│ [Detailed answer with formatting]       │
╰──────────────────────────────────────────╯

Execution Statistics
┏━━━━━━━━━━━━━┳━━━━━━━┓
┃ Metric      ┃ Value ┃
┡━━━━━━━━━━━━━╇━━━━━━━┩
│ Total Steps │ 3     │
│ Max Steps   │ 5     │
│ Messages    │ 6     │
└─────────────┴───────┘
```

### Verbose Output

Shows additional execution history with each message formatted as markdown.

## Sample Workflow Demo

Here's a complete workflow demonstration:

```bash
# 1. Check that the script works
./run-agent --help

# 2. Learn about the agent
./run-agent info

# 3. Run a simple task
./run-agent run "What is machine learning in one paragraph?"

# 4. Run a complex task with verbose output
./run-agent run "Create a 3-step plan to learn Python programming" --verbose

# 5. Run a research task with extended steps
./run-agent run "Compare renewable vs non-renewable energy sources" --max-steps 7
```

## Testing Without API Key

To test the CLI functionality without an API key:

```bash
# This will show the nice error message
./run-agent run "Test task"
```

Expected output:
```
╭────────── 🤖 LangGraph Agent ──────────╮
│ Task: Test task                        │
╰────────────────────────────────────────╯

⠹ Running agent...

Error: Error code: 401 - {'type': 'error', ...}
```

## Performance Tips

1. **Start Small**: Begin with simple tasks to understand the output format
2. **Use Verbose Mode**: Add `--verbose` to see the full execution trace
3. **Adjust Steps**: Increase `--max-steps` for complex tasks
4. **Monitor Output**: Watch the progress spinner to know the agent is working
5. **Check Statistics**: Review the execution stats table to understand performance

## Common Use Cases

### 1. Quick Questions
```bash
./run-agent run "What is the capital of France?"
```

### 2. Research Tasks
```bash
./run-agent run "Research the history of the Internet"
```

### 3. Analysis Tasks
```bash
./run-agent run "Analyze the pros and cons of electric vehicles"
```

### 4. Planning Tasks
```bash
./run-agent run "Create a study plan for learning Spanish"
```

### 5. Comparison Tasks
```bash
./run-agent run "Compare Python and JavaScript for web development"
```

## Troubleshooting

### Issue: "command not found"
**Solution**: Make sure you're in the /workspace directory and the script is executable
```bash
cd /workspace
chmod +x run-agent
./run-agent --help
```

### Issue: "No module named 'langgraph'"
**Solution**: The script should automatically use the venv. Check that .venv exists
```bash
ls -la .venv/
```

### Issue: "Authentication error"
**Solution**: Set your API key correctly
```bash
export ANTHROPIC_API_KEY=your_actual_key
./run-agent run "test"
```

### Issue: Agent takes too long
**Solution**: Reduce max steps or try a simpler task
```bash
./run-agent run "Simple question" --max-steps 3
```

## Next Steps

After running these demos:

1. Try your own custom tasks
2. Experiment with different max-steps values
3. Use verbose mode to understand the agent's thinking
4. Explore the source code in `src/gen/agent.py`
5. Read the full documentation in `README.md` and `AGENT_DESIGN.md`

## Success Indicators

You know the agent is working correctly when you see:
- ✓ Colored output with panels and tables
- ✓ Progress spinner during execution
- ✓ Formatted markdown results
- ✓ Execution statistics at the end
- ✓ Clear error messages when issues occur

Enjoy using your LangGraph Agent CLI!
