"""
LangGraph Weather Agent Implementation
This agent can fetch weather information for multiple cities using parallel tool calls.
"""

from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
import operator
import requests
from datetime import datetime


# Define the agent state
class AgentState(TypedDict):
    """State of the weather agent"""
    messages: Annotated[list, operator.add]
    city_requests: list[str]
    weather_data: dict


# Weather tool definitions
@tool
def get_weather_in_sf() -> dict:
    """Get current weather in San Francisco (SF)"""
    try:
        # Mock weather data - in production, this would call a real weather API
        weather_data = {
            "city": "San Francisco",
            "temperature": 65,
            "condition": "Partly Cloudy",
            "humidity": 72,
            "timestamp": datetime.now().isoformat()
        }
        return weather_data
    except Exception as e:
        return {"error": str(e), "city": "San Francisco"}


@tool
def get_weather_in_ldn() -> dict:
    """Get current weather in London (LDN)"""
    try:
        # Mock weather data - in production, this would call a real weather API
        weather_data = {
            "city": "London",
            "temperature": 55,
            "condition": "Rainy",
            "humidity": 85,
            "timestamp": datetime.now().isoformat()
        }
        return weather_data
    except Exception as e:
        return {"error": str(e), "city": "London"}


@tool
def get_weather_in_xyz() -> dict:
    """Get current weather in XYZ city"""
    try:
        # Mock weather data - in production, this would call a real weather API
        weather_data = {
            "city": "XYZ",
            "temperature": 78,
            "condition": "Sunny",
            "humidity": 45,
            "timestamp": datetime.now().isoformat()
        }
        return weather_data
    except Exception as e:
        return {"error": str(e), "city": "XYZ"}


# Define the tools list
weather_tools = [get_weather_in_sf, get_weather_in_ldn, get_weather_in_xyz]


# Agent node functions
def call_agent(state: AgentState) -> AgentState:
    """
    Agent node that decides which tools to call based on user input
    """
    messages = state["messages"]
    last_message = messages[-1]

    # Parse the user request to determine which cities to query
    user_input = last_message.content.lower() if hasattr(last_message, 'content') else ""

    # Determine which tools to call
    tool_calls = []
    if "sf" in user_input or "san francisco" in user_input or "all" in user_input:
        tool_calls.append({
            "name": "get_weather_in_sf",
            "args": {},
            "id": "call_sf"
        })

    if "ldn" in user_input or "london" in user_input or "all" in user_input:
        tool_calls.append({
            "name": "get_weather_in_ldn",
            "args": {},
            "id": "call_ldn"
        })

    if "xyz" in user_input or "all" in user_input:
        tool_calls.append({
            "name": "get_weather_in_xyz",
            "args": {},
            "id": "call_xyz"
        })

    # If no specific city mentioned, default to all
    if not tool_calls:
        tool_calls = [
            {"name": "get_weather_in_sf", "args": {}, "id": "call_sf"},
            {"name": "get_weather_in_ldn", "args": {}, "id": "call_ldn"},
            {"name": "get_weather_in_xyz", "args": {}, "id": "call_xyz"}
        ]

    # Create AI message with tool calls
    ai_message = AIMessage(
        content="",
        tool_calls=tool_calls
    )

    return {
        "messages": [ai_message],
        "city_requests": [call["name"] for call in tool_calls],
        "weather_data": state.get("weather_data", {})
    }


def execute_tools(state: AgentState) -> AgentState:
    """
    Execute the weather tools in parallel
    """
    messages = state["messages"]
    last_message = messages[-1]

    tool_results = []
    weather_data = state.get("weather_data", {})

    # Execute each tool call
    if hasattr(last_message, 'tool_calls'):
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_id = tool_call["id"]

            # Find and execute the tool
            for tool in weather_tools:
                if tool.name == tool_name:
                    result = tool.invoke({})
                    weather_data[result.get("city", "Unknown")] = result

                    tool_results.append(
                        ToolMessage(
                            content=str(result),
                            tool_call_id=tool_id,
                            name=tool_name
                        )
                    )
                    break

    return {
        "messages": tool_results,
        "city_requests": state["city_requests"],
        "weather_data": weather_data
    }


def format_response(state: AgentState) -> AgentState:
    """
    Format the weather data into a human-readable response
    """
    weather_data = state.get("weather_data", {})

    response_parts = ["Weather Report:\n"]
    for city, data in weather_data.items():
        if "error" in data:
            response_parts.append(f"\n{city}: Error - {data['error']}")
        else:
            response_parts.append(
                f"\n{city}:\n"
                f"  Temperature: {data['temperature']}°F\n"
                f"  Condition: {data['condition']}\n"
                f"  Humidity: {data['humidity']}%\n"
                f"  Updated: {data['timestamp']}"
            )

    response_message = AIMessage(content="\n".join(response_parts))

    return {
        "messages": [response_message],
        "city_requests": state["city_requests"],
        "weather_data": weather_data
    }


def should_continue(state: AgentState) -> Literal["execute_tools", "format_response"]:
    """
    Determine whether to execute tools or format the response
    """
    messages = state["messages"]
    last_message = messages[-1]

    # If the last message has tool calls, execute them
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "execute_tools"

    # Otherwise, format the response
    return "format_response"


# Build the graph
def create_weather_agent():
    """
    Create and compile the LangGraph weather agent
    """
    # Create the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("agent", call_agent)
    workflow.add_node("execute_tools", execute_tools)
    workflow.add_node("format_response", format_response)

    # Set the entry point
    workflow.set_entry_point("agent")

    # Add conditional edges
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "execute_tools": "execute_tools",
            "format_response": "format_response"
        }
    )

    # Add edge from execute_tools to format_response
    workflow.add_edge("execute_tools", "format_response")

    # Add edge from format_response to END
    workflow.add_edge("format_response", END)

    # Compile the graph
    app = workflow.compile()

    return app


# Main execution
if __name__ == "__main__":
    # Create the agent
    agent = create_weather_agent()

    # Example usage
    print("Weather Agent Ready!\n")

    # Test query
    initial_state = {
        "messages": [HumanMessage(content="Get weather for all cities")],
        "city_requests": [],
        "weather_data": {}
    }

    # Run the agent
    result = agent.invoke(initial_state)

    # Print the final response
    final_message = result["messages"][-1]
    print(final_message.content)
