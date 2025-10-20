"""
Gen - LangGraph Agent Package
A simple weather agent workflow using LangGraph
"""

from gen.agent import create_agent_graph, run_agent
from gen.cli import main as cli_main

__version__ = "0.1.0"
__all__ = ["create_agent_graph", "run_agent", "cli_main"]
