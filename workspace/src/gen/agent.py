"""LangGraph agent implementation for weather queries."""

from typing import TypedDict, Literal, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage
import random


class AgentState(TypedDict):
    """State for the LangGraph agent."""
    messages: Annotated[list, add_messages]
    city: str
    weather_data: dict
    next_action: str


def get_weather_in_sf(state: AgentState) -> AgentState:
    """Get weather in San Francisco."""
    weather_data = {
        "city": "San Francisco",
        "temperature": random.randint(50, 70),
        "condition": random.choice(["Sunny", "Foggy", "Partly Cloudy"]),
        "humidity": random.randint(40, 80),
    }
    state["weather_data"] = weather_data
    message_content = f"Weather in San Francisco: {weather_data['temperature']}°F, {weather_data['condition']}, Humidity: {weather_data['humidity']}%"
    return {
        **state,
        "messages": [AIMessage(content=message_content)]
    }


def get_weather_in_ldn(state: AgentState) -> AgentState:
    """Get weather in London."""
    weather_data = {
        "city": "London",
        "temperature": random.randint(40, 65),
        "condition": random.choice(["Rainy", "Cloudy", "Overcast", "Partly Cloudy"]),
        "humidity": random.randint(60, 90),
    }
    state["weather_data"] = weather_data
    message_content = f"Weather in London: {weather_data['temperature']}°F, {weather_data['condition']}, Humidity: {weather_data['humidity']}%"
    return {
        **state,
        "messages": [AIMessage(content=message_content)]
    }


def get_weather_in_xyz(state: AgentState) -> AgentState:
    """Get weather in XYZ (generic city)."""
    weather_data = {
        "city": "XYZ",
        "temperature": random.randint(30, 90),
        "condition": random.choice(["Sunny", "Rainy", "Cloudy", "Snowy", "Windy"]),
        "humidity": random.randint(30, 95),
    }
    state["weather_data"] = weather_data
    message_content = f"Weather in XYZ: {weather_data['temperature']}°F, {weather_data['condition']}, Humidity: {weather_data['humidity']}%"
    return {
        **state,
        "messages": [AIMessage(content=message_content)]
    }


def ui_node(state: AgentState) -> AgentState:
    """UI node - processes user input and determines next action."""
    # Get the last message (user query)
    if state.get("messages"):
        last_message = state["messages"][-1]

        # Handle both dict and LangChain message objects
        if hasattr(last_message, 'content'):
            content = last_message.content.lower()
        elif isinstance(last_message, dict):
            content = last_message.get("content", "").lower()
        else:
            content = str(last_message).lower()

        # Determine which city based on user input
        if "san francisco" in content or "sf" in content:
            state["city"] = "sf"
            state["next_action"] = "fastapi"
        elif "london" in content or "ldn" in content:
            state["city"] = "ldn"
            state["next_action"] = "fastapi"
        elif "xyz" in content:
            state["city"] = "xyz"
            state["next_action"] = "fastapi"
        else:
            # Default to a random city
            state["city"] = random.choice(["sf", "ldn", "xyz"])
            state["next_action"] = "fastapi"

    return state


def fastapi_node(state: AgentState) -> AgentState:
    """FastAPI node - routes to appropriate weather service."""
    # This node acts as a router/dispatcher
    city = state.get("city", "sf")
    state["next_action"] = f"weather_{city}"
    return state


def router(state: AgentState) -> str:
    """Router function to determine next node."""
    next_action = state.get("next_action", "")

    if next_action == "fastapi":
        return "fastapi"
    elif next_action == "weather_sf":
        return "weather_sf"
    elif next_action == "weather_ldn":
        return "weather_ldn"
    elif next_action == "weather_xyz":
        return "weather_xyz"
    else:
        return END


def create_weather_agent() -> StateGraph:
    """Create and configure the LangGraph weather agent."""
    # Initialize the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("ui", ui_node)
    workflow.add_node("fastapi", fastapi_node)
    workflow.add_node("weather_sf", get_weather_in_sf)
    workflow.add_node("weather_ldn", get_weather_in_ldn)
    workflow.add_node("weather_xyz", get_weather_in_xyz)

    # Set entry point
    workflow.set_entry_point("ui")

    # Add edges
    workflow.add_conditional_edges(
        "ui",
        router,
        {
            "fastapi": "fastapi",
            END: END
        }
    )

    workflow.add_conditional_edges(
        "fastapi",
        router,
        {
            "weather_sf": "weather_sf",
            "weather_ldn": "weather_ldn",
            "weather_xyz": "weather_xyz",
        }
    )

    # All weather nodes go to END
    workflow.add_edge("weather_sf", END)
    workflow.add_edge("weather_ldn", END)
    workflow.add_edge("weather_xyz", END)

    return workflow.compile()


def run_agent(query: str) -> dict:
    """Run the weather agent with a query."""
    agent = create_weather_agent()

    initial_state = {
        "messages": [{"role": "user", "content": query}],
        "city": "",
        "weather_data": {},
        "next_action": ""
    }

    result = agent.invoke(initial_state)
    return result
