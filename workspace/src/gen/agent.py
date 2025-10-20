"""
LangGraph Agent Implementation
Based on the diagram with FASTAPI, Weather, and UI components
"""
from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
import anthropic
import os


class AgentState(TypedDict):
    """State for the agent workflow"""
    messages: list[dict]
    city: str
    weather_data: dict | None
    next_action: str


def get_weather_node(state: AgentState) -> AgentState:
    """Get weather information for a city"""
    city = state.get("city", "San Francisco")

    # Simulated weather data (in production, would call a real weather API)
    weather_data = {
        "city": city,
        "temperature": "72°F",
        "condition": "Sunny",
        "humidity": "45%",
        "wind": "10 mph NW"
    }

    state["weather_data"] = weather_data
    state["messages"].append({
        "role": "assistant",
        "content": f"Retrieved weather data for {city}: {weather_data['condition']}, {weather_data['temperature']}"
    })
    state["next_action"] = "ui"
    return state


def ui_node(state: AgentState) -> AgentState:
    """Format and present the weather data to user"""
    weather = state.get("weather_data")

    if weather:
        formatted_response = f"""
🌤️  Weather Report for {weather['city']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🌡️  Temperature: {weather['temperature']}
☁️  Condition: {weather['condition']}
💧 Humidity: {weather['humidity']}
🌬️  Wind: {weather['wind']}
"""
        state["messages"].append({
            "role": "assistant",
            "content": formatted_response
        })
    else:
        state["messages"].append({
            "role": "assistant",
            "content": "No weather data available."
        })

    state["next_action"] = "end"
    return state


def fastapi_node(state: AgentState) -> AgentState:
    """Process the initial request and determine what to do"""
    messages = state.get("messages", [])

    # Use Claude to understand the request
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    # Get the last user message
    user_message = next((msg["content"] for msg in reversed(messages) if msg["role"] == "user"), "")

    # Simple pattern matching for demo
    if "weather" in user_message.lower() or "sf" in user_message.lower() or "san francisco" in user_message.lower():
        # Extract city from message or default to SF
        city = "San Francisco"  # Default based on diagram
        if "in" in user_message.lower():
            parts = user_message.lower().split("in")
            if len(parts) > 1:
                # Clean up the city name (remove punctuation)
                city = parts[-1].strip().rstrip('?!.,;:').title()

        state["city"] = city
        state["next_action"] = "get_weather"
    else:
        state["messages"].append({
            "role": "assistant",
            "content": "I can help you get weather information. Try asking 'Get weather in SF'"
        })
        state["next_action"] = "end"

    return state


def route_next(state: AgentState) -> Literal["get_weather", "ui", "end"]:
    """Route to the next node based on state"""
    next_action = state.get("next_action", "end")

    if next_action == "get_weather":
        return "get_weather"
    elif next_action == "ui":
        return "ui"
    else:
        return "end"


def create_agent_graph():
    """Create the LangGraph agent"""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("fastapi", fastapi_node)
    workflow.add_node("get_weather", get_weather_node)
    workflow.add_node("ui", ui_node)

    # Set entry point
    workflow.set_entry_point("fastapi")

    # Add edges
    workflow.add_conditional_edges(
        "fastapi",
        route_next,
        {
            "get_weather": "get_weather",
            "ui": "ui",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "get_weather",
        route_next,
        {
            "get_weather": "get_weather",
            "ui": "ui",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "ui",
        route_next,
        {
            "get_weather": "get_weather",
            "ui": "ui",
            "end": END
        }
    )

    # Compile the graph
    return workflow.compile()


def run_agent(query: str) -> list[dict]:
    """Run the agent with a query"""
    graph = create_agent_graph()

    initial_state = {
        "messages": [{"role": "user", "content": query}],
        "city": "",
        "weather_data": None,
        "next_action": ""
    }

    # Run the graph
    result = graph.invoke(initial_state)

    return result["messages"]
