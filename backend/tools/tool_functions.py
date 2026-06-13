from langchain.tools import tool
from database.db import SessionLocal
from database.models import Task
import google.generativeai as genai
from utils.model_client import generate as model_generate
from dotenv import load_dotenv
import os
from langchain_core.prompts import ChatPromptTemplate
from services.rag_service import search_similar_meetings_for_chat

@tool
def get_all_tasks():
    """
    Fetch all tasks from database.
    """

    db = SessionLocal()

    tasks = db.query(Task).all()

    result = []

    for task in tasks:

        result.append(
            {
                "id": task.id,
                "task": task.task,
                "owner": task.owner,
                "deadline": task.deadline,
                "priority": task.priority,
                "status": task.status
            }
        )

    db.close()

    return str(result)


from prompts.email_prompt import (
    EMAIL_SYSTEM_PROMPT,
    EMAIL_USER_PROMPT
)

prompt_template = ChatPromptTemplate.from_messages([
    (
        "system",
        EMAIL_SYSTEM_PROMPT
    ),
    (
        "user",
        EMAIL_USER_PROMPT
    )
])

def generate_followup_email(summary,tasks,tone):

    messages = prompt_template.format_messages(
        summary=summary,
        tasks=tasks,
        tone=tone
    )

    final_prompt = "\n".join(
        [msg.content for msg in messages]
    )

    response_text = model_generate(final_prompt)

    return response_text or ""

@tool
def search_meeting_memory(
    query: str
):
    """
    Search previous meetings.
    """
    
    results = search_similar_meetings_for_chat(
        query
    )

    return str(results)


@tool
def create_task(
    task_name: str,
    owner: str
):
    """
    Create a new task.
    """

    db = SessionLocal()

    task = Task(
        task=task_name,
        owner=owner,
        status="Pending"
    )

    db.add(task)

    task_name_created = task.task
    owner_created = task.owner

    db.commit()

    db.close()

    return (
        f"Task '{task_name_created}' "
        f"created for owner '{owner_created}'"
    )

@tool
def delete_task(
    task_name: str = None,
    owner: str = None,
    task_id: int = None
):
    """
    Delete tasks.

    Supports:
    -task_id: Deletes a specific task by ID.
    -task_name: Deletes a specific task by name.
    -owner: Deletes all tasks assigned to a specific owner.

    Examples:
    -Delete task 5
    -Delete Login API
    -Delete Rahul's tasks
    """

    db = SessionLocal()

    try:

        # Delete by ID
        if task_id is not None:

            task = (
                db.query(Task)
                .filter(Task.id == task_id)
                .first()
            )

            if not task:

                return (
                    f"Task with id "
                    f"{task_id} not found"
                )

            db.delete(task)

            db.commit()

            return (
                f"Task {task_id} deleted"
            )

        # Delete by Task Name
        elif task_name:

            task = (
                db.query(Task)
                .filter(Task.task == task_name)
                .first()
            )

            if not task:

                return (
                    f"Task '{task_name}' "
                    f"not found"
                )

            db.delete(task)

            db.commit()

            return (
                f"Task '{task_name}' "
                f"deleted"
            )

        # Delete by Owner
        elif owner:

            tasks = (
                db.query(Task)
                .filter(Task.owner == owner)
                .all()
            )

            if not tasks:

                return (
                    f"No tasks found "
                    f"for owner '{owner}'"
                )

            count = len(tasks)

            for task in tasks:

                db.delete(task)

            db.commit()

            return (
                f"{count} task(s) deleted "
                f"for owner '{owner}'"
            )

        else:

            return (
                "Please provide "
                "task_id, task_name "
                "or owner"
            )

    finally:

        db.close()
    
@tool
def update_task(
    task_id: int,
    owner: str = None,
    deadline: str = None,
    priority: str = None,
    status: str = None,
    task_name: str = None
):
    """
Update task details.

Supports:
- task_id
- owner
- priority
- deadline
- status
- task_name

"""

    db = SessionLocal()

    try:

        task = (
            db.query(Task)
            .filter(Task.id == task_id)
            .first()
        )

        if not task:

            return (
                f"Task with id "
                f"{task_id} not found"
            )

        updated_fields = []

        if task_name:

            task.task = task_name

            updated_fields.append(
                f"task_name={task_name}"
            )

        if owner:

            task.owner = owner

            updated_fields.append(
                f"owner={owner}"
            )

        if deadline:

            task.deadline = deadline

            updated_fields.append(
                f"deadline={deadline}"
            )

        if priority:

            task.priority = priority

            updated_fields.append(
                f"priority={priority}"
            )

        if status:

            task.status = status

            updated_fields.append(
                f"status={status}"
            )

        if not updated_fields:

            return (
                "No update fields provided"
            )

        db.commit()

        return (
            f"Task {task_id} updated. "
            f"Updated fields: "
            f"{', '.join(updated_fields)}"
        )

    finally:

        db.close()