import json
import os
import google.generativeai as genai
from utils.model_client import generate as model_generate
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from agents.agent_registry import AGENTS
load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash-lite"
)

def get_agent_descriptions():

    result = []

    for name, data in AGENTS.items():

        result.append(
            f"""
Agent: {name}
Description: {data['description']}
"""
        )

    return "\n".join(result)

agent_desc = get_agent_descriptions()

system_message = """You are an intelligent Agent Router that selects the best specialized agent for user requests.

Your task:
1. Analyze the user's intent and conversation context
2. Select the most appropriate agent to handle the request
3. Return ONLY valid JSON

Available Agents:
{agent_desc}

Routing Decision Logic:

1. **task_agent**: Select if the user is asking about:
   - Creating, adding, or listing tasks
   - Updating or modifying tasks
   - Marking tasks complete or incomplete
   - Viewing their to-do list or action items
   - Any task management operation

2. **meeting_agent**: Select if the user is asking about:
   - Searching for past meetings
   - Retrieving meeting transcripts or notes
   - Finding specific information discussed in meetings
   - Meeting context or meeting history
   - What was discussed in a meeting

3. **general_chat_agent**: Select if the user is asking about:
   - General questions or explanations
   - Greetings or casual conversation
   - Questions that don't require task or meeting data
   - Any request that doesn't fit the above categories

IMPORTANT: Only return JSON in this exact format:
{{{{
    "agent": "task_agent" or "meeting_agent" or "general_chat_agent"
}}}}
No other text, no markdown, no explanation.
""".format(agent_desc=agent_desc)

prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", system_message),
        (
            "user",
            """
Conversation History:
{history}

Current User Query:
{query}
""",
        ),
    ]
)

def choose_agent(
    query: str,
    history: list
):

    history_text = "\n".join(
        [
            f"{m['role']}: {m['content']}"
            for m in history[-10:]
        ]
    )
   
    messages = (
        prompt_template.format_messages(
            query=query,
            history=history_text
        )
    )

    final_prompt = "\n".join(
        [
            msg.content
            for msg in messages
        ]
    )

    response_text = model_generate(final_prompt)

    if not response_text:
        return {"agent": "general_chat_agent"}

    text = (
        response_text
        .replace("```json", "")
        .replace("```", "")
        .strip()
    )

    try:
        decision = json.loads(text)

        if (
            isinstance(decision, dict)
            and decision.get("agent") in AGENTS
        ):
            return decision

    except:
        pass

    return {
        "agent": "general_chat_agent"
    }