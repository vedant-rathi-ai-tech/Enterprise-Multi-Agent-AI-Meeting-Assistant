from tools.tool_registry import TASK_TOOLS
from tools.tool_registry import MEETING_TOOLS

AGENTS = {
    "task_agent": {
        "description": "Manages all task-related operations: create, read, update, delete, and mark tasks as complete. Use this for any request involving to-do items, action items, or task management.",
        "tools": TASK_TOOLS
    },

    "meeting_agent": {
        "description": "Retrieves and searches meeting information, transcripts, and meeting context from the vector database. Use this when users ask about past meetings, want to search for specific meeting content, or need meeting-related details.",
        "tools": MEETING_TOOLS
    },

    "general_chat_agent": {
        "description": "Handles general conversation, greetings, casual questions, explanations, and any queries that don't require task or meeting operations.",
        "tools": []
    }
}