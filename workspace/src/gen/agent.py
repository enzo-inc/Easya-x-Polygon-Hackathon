"""LangGraph agent implementation based on the provided diagram.

This module implements a weather agent that routes requests to different
city-specific weather tools (SF, LDN, XYZ).
"""

from typing import Annotated, Literal, TypedDict
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State for the weather agent."""
    messages: Annotated[list, add_messages]
    city: str | None
    weather_data: dict | None


def ui_node(state: AgentState) -> AgentState:
    """UI node - entry point for user interactions."""
    messages = state["messages"]
    last_message = messages[-1] if messages else None

    # Extract city from message (simple parsing)
    # Handle both dict and message objects
    if hasattr(last_message, "content"):
        content = str(last_message.content).lower()
    elif isinstance(last_message, dict):
        content = str(last_message.get("content", "")).lower()
    else:
        content = ""

    city = None
    if "san francisco" in content or "sf" in content:
        city = "SF"
    elif "london" in content or "ldn" in content:
        city = "LDN"
    else:
        # Default to XYZ for other cities
        city = "XYZ"

    return {
        **state,
        "city": city,
        "messages": messages
    }


def fastapi_node(state: AgentState) -> AgentState:
    """FastAPI node - routes to appropriate weather tool."""
    # This node acts as a router based on the city
    return state


def get_weather_sf(state: AgentState) -> AgentState:
    """Get weather for San Francisco."""
    weather_data = {
        "city": "San Francisco",
        "temperature": "68°F",
        "condition": "Partly Cloudy",
        "humidity": "65%"
    }

    return {
        **state,
        "weather_data": weather_data,
        "messages": [{
            "role": "assistant",
            "content": f"Weather in San Francisco: {weather_data['temperature']}, {weather_data['condition']}"
        }]
    }


def get_weather_ldn(state: AgentState) -> AgentState:
    """Get weather for London."""
    weather_data = {
        "city": "London",
        "temperature": "55°F",
        "condition": "Rainy",
        "humidity": "80%"
    }

    return {
        **state,
        "weather_data": weather_data,
        "messages": [{
            "role": "assistant",
            "content": f"Weather in London: {weather_data['temperature']}, {weather_data['condition']}"
        }]
    }


def get_weather_xyz(state: AgentState) -> AgentState:
    """Get weather for other cities."""
    weather_data = {
        "city": "Generic City",
        "temperature": "72°F",
        "condition": "Sunny",
        "humidity": "50%"
    }

    return {
        **state,
        "weather_data": weather_data,
        "messages": [{
            "role": "assistant",
            "content": f"Weather in Generic City: {weather_data['temperature']}, {weather_data['condition']}"
        }]
    }


def route_to_weather_tool(state: AgentState) -> Literal["get_weather_sf", "get_weather_ldn", "get_weather_xyz"]:
    """Route to the appropriate weather tool based on city."""
    city = state.get("city", "XYZ")

    if city == "SF":
        return "get_weather_sf"
    elif city == "LDN":
        return "get_weather_ldn"
    else:
        return "get_weather_xyz"


def create_agent_graph() -> StateGraph:
    """Create the LangGraph agent based on the diagram.

    Flow:
    START -> ui -> fastapi -> [weather tool based on city] -> END
    """
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("ui", ui_node)
    workflow.add_node("fastapi", fastapi_node)
    workflow.add_node("get_weather_sf", get_weather_sf)
    workflow.add_node("get_weather_ldn", get_weather_ldn)
    workflow.add_node("get_weather_xyz", get_weather_xyz)

    # Add edges
    workflow.add_edge(START, "ui")
    workflow.add_edge("ui", "fastapi")

    # Conditional routing from fastapi to weather tools
    workflow.add_conditional_edges(
        "fastapi",
        route_to_weather_tool,
        {
            "get_weather_sf": "get_weather_sf",
            "get_weather_ldn": "get_weather_ldn",
            "get_weather_xyz": "get_weather_xyz",
        }
    )

    # All weather tools lead to END
    workflow.add_edge("get_weather_sf", END)
    workflow.add_edge("get_weather_ldn", END)
    workflow.add_edge("get_weather_xyz", END)

    return workflow.compile()


def run_agent(query: str) -> dict:
    """Run the agent with a query.

    Args:
        query: User query about weather

    Returns:
        Final state with weather data and messages
    """
    graph = create_agent_graph()

    initial_state: AgentState = {
        "messages": [{"role": "user", "content": query}],
        "city": None,
        "weather_data": None
    }

    result = graph.invoke(initial_state)
    return result
