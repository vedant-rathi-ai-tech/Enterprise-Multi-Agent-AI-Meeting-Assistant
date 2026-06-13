from typing import TypedDict

import os
import google.generativeai as genai
from utils.model_client import generate as model_generate

from langgraph.graph import (
    StateGraph,
    END
)

from agents.agent_router import choose_agent

from agents.tool_router import choose_tool

from tools.tool_registry import TOOLS


class AgentState(TypedDict):

    query: str

    chat_history: list

    confirm_action: bool | None

    selected_agent: str

    selected_tool: str

    tool_parameters: dict

    result: str

    final_answer: str

    requires_confirmation: bool

    confirmation_prompt: str

    pending_tool: str

    pending_tool_parameters: dict


def select_agent_node(
    state
):

    decision = choose_agent(
        query=state["query"],
        history=state["chat_history"]
    )

    state["selected_agent"] = (
        decision["agent"]
    )

    return state


def general_chat_node(
    state
):

    history_text = "\n".join(
        [
            f"{msg['role']}: {msg['content']}"
            for msg in state["chat_history"][-10:]
        ]
    )

    prompt = f"""
Conversation History:

{history_text}

User Query:

{state["query"]}

Respond naturally.

Do not mention tools.
Do not mention agents.
"""

    response_text = model_generate(prompt)

    state["final_answer"] = (
        response_text or ""
    )

    return state


def route_agent(
    state
):

    if (state["selected_agent"] == "general_agent"):
        return "general_chat"

    return "select_tool"


def select_tool_node(
    state
):

    decision = choose_tool(
        query=state["query"],
        history=state["chat_history"],
        agent_name=state["selected_agent"]
    )

    state["selected_tool"] = (
        decision["tool"]
    )

    state["tool_parameters"] = (
        decision["parameters"]
    )

    return state


def execute_tool_node(
    state
):

    # No yes/no confirmation gating.
    state["requires_confirmation"] = False
    state["confirmation_prompt"] = ""
    state["pending_tool"] = ""
    state["pending_tool_parameters"] = {}

    selected_tool = state.get("selected_tool")

    tool = TOOLS.get(selected_tool)

    if not tool:

        state["result"] = "Tool not found"
        return state

    try:

        result = tool.invoke(state["tool_parameters"])
        state["result"] = str(result)

        # Provide a non-empty fallback for mutating tools if needed.
        if selected_tool in {"create_task", "update_task", "delete_task"}:
            state["final_answer"] = state["result"]

    except Exception as e:

        state["result"] = str(e)
        if selected_tool in {"create_task", "update_task", "delete_task"}:
            state["final_answer"] = state["result"]

    return state


def answer_generation_node(
    state
):

    history_text = "\n".join(
        [
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in state["chat_history"][-10:]
        ]
    )

    prompt = f"""
You are a helpful AI assistant.

Conversation History:

{history_text}

Current User Query:

{state["query"]}

Selected Agent:

{state["selected_agent"]}

Selected Tool:

{state["selected_tool"]}

Tool Result:

{state["result"]}

Instructions:

- Answer naturally.
- Use conversation history when relevant.
- Do not mention internal agents.
- Do not mention tool names.
- Do not mention system architecture.
- If the action succeeded, explain the outcome naturally.
- If the action failed, explain the error naturally.
- If data is returned, summarize it clearly.
- Keep responses concise but useful.
"""

    try:

        response_text = model_generate(prompt)

        state["final_answer"] = (
            (response_text or "").strip()
        )

    except Exception as e:

        state["final_answer"] = (
            f"Sorry, I encountered an error while generating the response: {str(e)}"
        )

    return state


workflow = StateGraph(
    AgentState
)

workflow.add_node(
    "select_agent",
    select_agent_node
)

workflow.add_node(
    "select_tool",
    select_tool_node
)

workflow.add_node(
    "execute_tool",
    execute_tool_node
)

workflow.add_node(
    "generate_answer",
    answer_generation_node
)

workflow.add_node(
    "general_chat",
    general_chat_node
)

workflow.set_entry_point(
    "select_agent"
)

workflow.add_conditional_edges(
    "select_agent",
    route_agent,
    {
        "general_chat":
            "general_chat",

        "select_tool":
            "select_tool"
    }
)

workflow.add_edge(
    "select_tool",
    "execute_tool"
)

# Allow execution directly when confirmation is provided (pending_tool already present)
workflow.add_edge(
    "execute_tool",
    "generate_answer"
)

workflow.add_edge(
    "execute_tool",
    "generate_answer"
)

workflow.add_edge(
    "general_chat",
    END
)

workflow.add_edge(
    "generate_answer",
    END
)

graph = workflow.compile()

