"""
LangGraph Agent Implementation
Based on the diagram: Get Weather in SF -> FASTAPI -> UI
"""
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State for the agent graph"""
    messages: Annotated[list, add_messages]
    weather_data: dict | None
    api_response: dict | None
    user_input: str | None


def get_weather_node(state: AgentState) -> AgentState:
    """
    Node: Get Weather in SF
    This node processes the request to get weather information
    """
    print("🌤️  [Get Weather in SF] Processing weather request...")

    # Extract user input
    user_input = state.get("user_input", "Get weather in San Francisco")

    # Simulate weather data preparation
    weather_request = {
        "location": "San Francisco",
        "requested_by": "agent",
        "query": user_input
    }

    return {
        **state,
        "weather_data": weather_request,
        "messages": state.get("messages", []) + [
            {"role": "assistant", "content": f"Preparing to fetch weather for San Francisco"}
        ]
    }


def fastapi_node(state: AgentState) -> AgentState:
    """
    Node: FASTAPI
    This node simulates calling a FastAPI endpoint for weather data
    """
    print("🚀 [FASTAPI] Calling weather API...")

    weather_data = state.get("weather_data", {})
    location = weather_data.get("location", "Unknown")

    # Simulate API call response
    api_response = {
        "location": location,
        "temperature": "68°F",
        "conditions": "Partly Cloudy",
        "humidity": "65%",
        "wind": "10 mph W",
        "status": "success"
    }

    return {
        **state,
        "api_response": api_response,
        "messages": state.get("messages", []) + [
            {"role": "assistant", "content": f"Received weather data for {location}"}
        ]
    }


def ui_node(state: AgentState) -> AgentState:
    """
    Node: UI
    This node formats and displays the final output to the user
    """
    print("🖥️  [UI] Formatting output...")

    api_response = state.get("api_response", {})

    if api_response.get("status") == "success":
        formatted_output = f"""
╔══════════════════════════════════════╗
║   Weather Report for {api_response.get('location', 'N/A')}   ║
╠══════════════════════════════════════╣
║  Temperature: {api_response.get('temperature', 'N/A')}
║  Conditions:  {api_response.get('conditions', 'N/A')}
║  Humidity:    {api_response.get('humidity', 'N/A')}
║  Wind:        {api_response.get('wind', 'N/A')}
╚══════════════════════════════════════╝
        """
        print(formatted_output)
    else:
        print("❌ Error retrieving weather data")

    return {
        **state,
        "messages": state.get("messages", []) + [
            {"role": "assistant", "content": "Weather report displayed successfully"}
        ]
    }


def create_agent_graph() -> StateGraph:
    """
    Create the LangGraph agent based on the diagram structure:
    START -> Get Weather in SF -> FASTAPI -> UI -> END
    """
    # Initialize the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("get_weather", get_weather_node)
    workflow.add_node("fastapi", fastapi_node)
    workflow.add_node("ui", ui_node)

    # Define edges (flow)
    workflow.set_entry_point("get_weather")
    workflow.add_edge("get_weather", "fastapi")
    workflow.add_edge("fastapi", "ui")
    workflow.add_edge("ui", END)

    return workflow.compile()


def run_agent(user_input: str = "Get weather in San Francisco"):
    """
    Run the agent with the given user input
    """
    print(f"\n{'='*50}")
    print(f"🤖 Starting LangGraph Agent")
    print(f"{'='*50}\n")
    print(f"📝 User Input: {user_input}\n")

    # Create the agent graph
    app = create_agent_graph()

    # Initialize state
    initial_state = {
        "messages": [{"role": "user", "content": user_input}],
        "weather_data": None,
        "api_response": None,
        "user_input": user_input
    }

    # Run the agent
    final_state = app.invoke(initial_state)

    print(f"\n{'='*50}")
    print(f"✅ Agent Execution Complete")
    print(f"{'='*50}\n")

    return final_state


if __name__ == "__main__":
    # Test the agent
    run_agent()
