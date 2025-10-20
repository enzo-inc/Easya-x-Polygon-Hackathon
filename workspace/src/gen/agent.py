"""LangGraph Agent Implementation"""

from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
import operator
from anthropic import Anthropic


class AgentState(TypedDict):
    """State of the agent workflow"""
    messages: Annotated[Sequence[dict], operator.add]
    task: str
    plan: str
    current_step: int
    max_steps: int
    result: str
    should_continue: bool


def create_agent_graph(api_key: str) -> StateGraph:
    """Create the LangGraph agent workflow

    Args:
        api_key: Anthropic API key

    Returns:
        Compiled StateGraph
    """
    client = Anthropic(api_key=api_key)

    def planner(state: AgentState) -> AgentState:
        """Plan the task execution"""
        task = state["task"]

        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": f"Create a detailed plan to accomplish this task: {task}\nProvide a step-by-step plan."
            }]
        )

        plan = response.content[0].text

        return {
            **state,
            "plan": plan,
            "current_step": 0,
            "messages": state.get("messages", []) + [{
                "role": "assistant",
                "content": f"Plan created:\n{plan}"
            }]
        }

    def executor(state: AgentState) -> AgentState:
        """Execute the current step of the plan"""
        task = state["task"]
        plan = state["plan"]
        current_step = state["current_step"]

        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            messages=[{
                "role": "user",
                "content": f"Task: {task}\nPlan: {plan}\n\nExecute step {current_step + 1} of the plan. Provide the result."
            }]
        )

        result = response.content[0].text

        return {
            **state,
            "current_step": current_step + 1,
            "result": result,
            "messages": state.get("messages", []) + [{
                "role": "assistant",
                "content": f"Step {current_step + 1} result:\n{result}"
            }]
        }

    def reviewer(state: AgentState) -> AgentState:
        """Review the execution and decide if we should continue"""
        task = state["task"]
        result = state["result"]
        current_step = state["current_step"]
        max_steps = state.get("max_steps", 5)

        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=512,
            messages=[{
                "role": "user",
                "content": f"Task: {task}\nCurrent result: {result}\n\nIs this task complete? Respond with only 'yes' or 'no'."
            }]
        )

        review = response.content[0].text.strip().lower()
        should_continue = "no" in review and current_step < max_steps

        return {
            **state,
            "should_continue": should_continue,
            "messages": state.get("messages", []) + [{
                "role": "assistant",
                "content": f"Review: {'Continue' if should_continue else 'Complete'}"
            }]
        }

    def should_continue(state: AgentState) -> str:
        """Determine if we should continue or end"""
        return "executor" if state.get("should_continue", False) else END

    # Build the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("planner", planner)
    workflow.add_node("executor", executor)
    workflow.add_node("reviewer", reviewer)

    # Add edges
    workflow.set_entry_point("planner")
    workflow.add_edge("planner", "executor")
    workflow.add_edge("executor", "reviewer")
    workflow.add_conditional_edges(
        "reviewer",
        should_continue,
        {
            "executor": "executor",
            END: END
        }
    )

    return workflow.compile()


def run_agent(task: str, api_key: str, max_steps: int = 5) -> dict:
    """Run the agent on a task

    Args:
        task: The task to accomplish
        api_key: Anthropic API key
        max_steps: Maximum number of execution steps

    Returns:
        Final state after execution
    """
    graph = create_agent_graph(api_key)

    initial_state = {
        "messages": [],
        "task": task,
        "plan": "",
        "current_step": 0,
        "max_steps": max_steps,
        "result": "",
        "should_continue": True
    }

    final_state = graph.invoke(initial_state)
    return final_state
