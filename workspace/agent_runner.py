#!/usr/bin/env python3
"""Agent runner script for executing Claude Agent SDK inside Docker containers.

This script runs inside the Docker container and uses the Claude Agent SDK
to process prompts and generate code. It streams events as JSON to stdout for
the host to parse and log.
"""

import asyncio
import json
import os
import sys
import uuid
from typing import Any

from claude_agent_sdk import (
    ClaudeAgentOptions,
    ClaudeSDKClient,
    create_sdk_mcp_server,
    tool,
)
from claude_agent_sdk import (
    AssistantMessage,
    ResultMessage,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
)


def log_event(event_type: str, data: Any) -> None:
    """Output a structured event as JSON to stdout."""
    event = {"type": event_type, "data": data}
    print(json.dumps(event), flush=True)


def ask_user_question_impl(question: str, options: list[dict[str, str]]) -> str:
    """Ask the user a question and wait for their answer.

    This function communicates with the host API to send questions
    to the user via WebSocket and receive answers.

    Args:
        question: The question to ask
        options: List of options with 'label', 'value', and optional 'description'

    Returns:
        The user's answer as a string
    """
    import requests

    # Get environment variables
    project_id = os.environ.get("PROJECT_ID")
    agent_secret = os.environ.get("AGENT_SECRET")
    api_base_url = os.environ.get("API_BASE_URL", "http://host.docker.internal:3001")

    if not project_id or not agent_secret:
        log_event(
            "error",
            {"message": "Missing PROJECT_ID or AGENT_SECRET environment variables"},
        )
        return "Unable to ask question - configuration error"

    # Generate unique question ID
    question_id = f"q_{uuid.uuid4().hex[:12]}"

    # Prepare request
    url = f"{api_base_url}/internal/projects/{project_id}/agent-question"
    payload = {
        "agentSecret": agent_secret,
        "questionId": question_id,
        "question": question,
        "options": options,
    }

    try:
        log_event("asking_question", {"question": question})

        # Make request (this will block until user answers)
        response = requests.post(url, json=payload, timeout=300)  # 5 minute timeout
        response.raise_for_status()

        result = response.json()
        answer = result.get("answer", "")

        log_event("received_answer", {"questionId": question_id, "answer": answer})
        return answer

    except requests.exceptions.Timeout:
        log_event("error", {"message": "Timeout waiting for user answer"})
        return "User did not respond in time"
    except Exception as e:
        log_event("error", {"message": f"Failed to ask question: {str(e)}"})
        return f"Error asking question: {str(e)}"


# Define custom tool for asking user questions using @tool decorator
@tool(
    "ask_user_question",
    "Ask the user a question when you need clarification or additional information. The user will be prompted via the UI and their answer will be returned to you.",
    {
        "question": str,
        "options": {
            "type": "array",
            "description": "Suggested answer options for the user",
            "items": {
                "type": "object",
                "properties": {
                    "label": {"type": "string", "description": "Display label"},
                    "value": {
                        "type": "string",
                        "description": "Value to return if selected",
                    },
                    "description": {
                        "type": "string",
                        "description": "Optional explanation",
                    },
                },
                "required": ["label", "value"],
            },
        },
    },
)
async def ask_user_question_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Tool handler for asking user questions."""
    question = args.get("question", "")
    options = args.get("options", [])

    # Call the implementation (sync function)
    answer = ask_user_question_impl(question, options)

    return {"content": [{"type": "text", "text": answer}]}


async def main() -> int:
    """Run the agent with the provided prompt."""
    if len(sys.argv) < 2:
        log_event("error", {"message": "Usage: agent_runner.py <prompt>"})
        return 1

    prompt = sys.argv[1]

    try:
        log_event("status", {"message": "Initializing Claude Agent SDK"})

        # Create SDK MCP server with custom tools
        user_interaction_server = create_sdk_mcp_server(
            name="user_interaction", version="1.0.0", tools=[ask_user_question_tool]
        )

        # Configure agent options
        options = ClaudeAgentOptions(
            mcp_servers={"user_interaction": user_interaction_server},
            allowed_tools=[
                "mcp__user_interaction__ask_user_question",
                # Add other tools as needed
                "Read",
                "Write",
                "Edit",
                "Bash",
                "Glob",
                "Grep",
            ],
            permission_mode="bypassPermissions",  # Or use appropriate permission mode
            include_partial_messages=False,  # Set to True if you want partial streaming
        )

        log_event("status", {"message": "Starting agent execution"})

        # Use ClaudeSDKClient for proper streaming
        async with ClaudeSDKClient(options=options) as client:
            # Send the prompt
            await client.query(prompt)

            # Process messages as they arrive
            async for message in client.receive_messages():
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            log_event("text", {"text": block.text})
                        elif isinstance(block, ThinkingBlock):
                            log_event(
                                "thinking",
                                {
                                    "text": block.thinking,
                                    "signature": getattr(block, "signature", ""),
                                },
                            )
                        elif isinstance(block, ToolUseBlock):
                            log_event(
                                "tool_use",
                                {"tool_name": block.name, "input": block.input},
                            )
                        elif isinstance(block, ToolResultBlock):
                            log_event(
                                "tool_result",
                                {
                                    "tool_use_id": block.tool_use_id,
                                    "content": block.content,
                                    "is_error": block.is_error or False,
                                },
                            )

                elif isinstance(message, SystemMessage):
                    log_event("system", {"subtype": message.subtype, "data": message.data})

                elif isinstance(message, ResultMessage):
                    log_event(
                        "result",
                        {
                            "subtype": message.subtype,
                            "duration_ms": message.duration_ms,
                            "duration_api_ms": message.duration_api_ms,
                            "is_error": message.is_error,
                            "num_turns": message.num_turns,
                            "session_id": message.session_id,
                            "total_cost_usd": message.total_cost_usd,
                            "usage": message.usage,
                            "result": message.result,
                        },
                    )
                    # Result message indicates completion
                    break

        log_event("status", {"message": "Agent execution completed successfully"})
        return 0

    except ImportError as e:
        log_event(
            "error",
            {
                "message": f"Failed to import claude_agent_sdk: {e}",
                "hint": "Ensure claude-agent-sdk package is installed",
            },
        )
        return 1
    except Exception as e:
        log_event(
            "error", {"message": f"Agent execution failed: {str(e)}", "type": type(e).__name__}
        )
        import traceback

        log_event("error", {"traceback": traceback.format_exc()})
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
