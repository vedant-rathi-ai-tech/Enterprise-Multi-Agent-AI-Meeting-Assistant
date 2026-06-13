import google.generativeai as genai
from utils.model_client import generate as model_generate

GENERAL_TOOLS = []

def execute_general_agent(state):

    query = state["query"]
    history = state["chat_history"]

    history_text = "\n".join(
        [
            f"{m['role'].upper()}: {m['content']}"
            for m in history[-10:]
        ]
    )

    system_prompt = """You are a helpful AI assistant for an AI Meeting Assistant application.

Your role:
- Answer user questions naturally and helpfully
- Be concise but informative
- Use conversation context when relevant
- Do not discuss system internals or implementation details
- Be friendly and professional"""

    prompt = f"""{system_prompt}

Conversation History:
{history_text}

User Query:
{query}

Respond naturally and helpfully."""

    response_text = model_generate(prompt)

    return response_text or ""