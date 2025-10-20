"""LangGraph agent implementation."""

from typing import Annotated, TypedDict, Literal
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool
import os


class State(TypedDict):
    """Agent state."""
    messages: Annotated[list, add_messages]


@tool
def get_weather(location: str) -> str:
    """Get the current weather for a location.

    Args:
        location: The city and state, e.g., 'San Francisco, CA'

    Returns:
        Weather information as a string
    """
    # Mock weather data
    weather_data = {
        "San Francisco": "Sunny, 72°F",
        "SF": "Sunny, 72°F",
        "New York": "Cloudy, 65°F",
        "Los Angeles": "Partly Cloudy, 75°F",
        "Seattle": "Rainy, 58°F",
    }

    # Normalize location
    location_normalized = location.split(',')[0].strip()

    weather = weather_data.get(location_normalized, "Weather data not available")
    return f"The weather in {location} is: {weather}"


# Define tools list
tools = [get_weather]


def call_model(state: State) -> State:
    """Call the LLM with tools."""
    # Initialize the model with tools
    model = ChatAnthropic(
        model="claude-3-5-sonnet-20241022",
        api_key=os.environ.get("ANTHROPIC_API_KEY"),
        temperature=0
    )
    model_with_tools = model.bind_tools(tools)

    messages = state["messages"]
    response = model_with_tools.invoke(messages)

    return {"messages": [response]}


def should_continue(state: State) -> Literal["tools", "end"]:
    """Determine if we should continue or end."""
    messages = state["messages"]
    last_message = messages[-1]

    # If there are tool calls, continue to tools node
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"

    return "end"


def create_agent() -> StateGraph:
    """Create the LangGraph agent."""
    # Create tool node
    tool_node = ToolNode(tools)

    # Create the graph
    workflow = StateGraph(State)

    # Add nodes
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)

    # Set entry point
    workflow.set_entry_point("agent")

    # Add conditional edges
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END
        }
    )

    # Add edge from tools back to agent
    workflow.add_edge("tools", "agent")

    # Compile the graph
    return workflow.compile()


def run_agent(user_input: str) -> str:
    """Run the agent with user input.

    Args:
        user_input: The user's question or request

    Returns:
        The agent's response
    """
    agent = create_agent()

    # Initialize state with a HumanMessage
    initial_state = {
        "messages": [HumanMessage(content=user_input)]
    }

    # Run the agent
    result = agent.invoke(initial_state)

    # Extract final response
    final_message = result["messages"][-1]

    if isinstance(final_message, AIMessage):
        return final_message.content

    return str(final_message.content)
