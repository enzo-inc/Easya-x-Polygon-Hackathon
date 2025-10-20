#!/bin/bash
# Launcher script for the LangGraph Weather Agent

# Activate the virtual environment and run the agent
exec /workspace/.venv/bin/run-agent "$@"
