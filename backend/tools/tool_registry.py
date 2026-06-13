from tools.tool_functions import get_all_tasks,create_task,update_task,delete_task,search_meeting_memory

MEETING_TOOLS = [
    "search_meeting_memory"
]

TASK_TOOLS = [
    "get_all_tasks",
    "create_task",
    "update_task",
    "delete_task"
]

TOOLS = {
    "get_all_tasks": get_all_tasks,
    "create_task": create_task,
    "update_task": update_task,
    "delete_task": delete_task,
    "search_meeting_memory": search_meeting_memory,
}