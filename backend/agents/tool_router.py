import json
import os
import google.generativeai as genai
from utils.model_client import generate as model_generate
import re
from dotenv import load_dotenv
from agents.agent_registry import AGENTS
from tools.tool_registry import TOOLS
load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash-lite"
)

system_message = """
You are a Tool Selector for a specific agent. Your job is to select the most appropriate tool to execute the user's request.

REQUIREMENT: Return ONLY valid JSON. No explanation, no markdown, no extra text.

Available Tools for this agent:
{tools}

Decision Logic:
- Analyze what the user is asking for
- Match it to the tool that best fulfills the request
- Consider the tool's purpose and parameters
- If multiple tools could work, choose the most direct one
- If NO tool is needed (e.g., user is asking for general info), return tool: null

JSON Response Format (EXACT):
{{
    "tool": "tool_name_here" or null,
    "parameters": {{}}
}}

IMPORTANT: Only return valid JSON. Nothing else.
"""


def get_allowed_tools(agent_name):
    
    allowed_tools = AGENTS[agent_name]["tools"]

    tool_metadata = []

    for tool_name in allowed_tools:

        tool = TOOLS[tool_name]

        tool_metadata.append(
            f"""
Tool:
{tool_name}

Description:
{tool.description}

Arguments:
{tool.args}
"""
        )

    return tool_metadata   


def choose_tool(
    query: str,
    history: list,
    agent_name: str
):

    tool_metadata = get_allowed_tools(agent_name)
    
    history_text = "\n".join(
        [
            f"{m['role'].upper()}: {m['content']}"
            for m in history[-10:]
        ]
    )

    tools_str = "\n".join(tool_metadata) if tool_metadata else "(No tools available for this agent)"
    
    system_msg = system_message.replace("{tools}", tools_str)

    final_prompt = f"""{system_msg}

Conversation History:
{history_text}

Current User Query:
{query}"""

    response_text = model_generate(final_prompt)

    text = (
            response_text
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

    try:
        decision = json.loads(text)
        return decision
    except Exception:
        return {"tool": None, "parameters": {}}