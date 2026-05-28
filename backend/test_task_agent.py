from agents.task_agent import extract_tasks

transcript = """
Rahul will complete login API by Friday.

Sneha will finish frontend integration by Monday.

QA testing starts Tuesday.

Authentication deployment is blocked.
"""

tasks = extract_tasks(transcript)

print(tasks)