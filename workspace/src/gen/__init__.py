"""Weather Agent package.

A LangGraph-based agent for querying weather information.
"""

from gen.agent import create_agent_graph, run_agent, AgentState
from gen.cli import app as cli_app

__version__ = "0.1.0"
__all__ = ["create_agent_graph", "run_agent", "AgentState", "cli_app"]
