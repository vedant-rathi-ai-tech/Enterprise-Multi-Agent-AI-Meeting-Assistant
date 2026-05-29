EMAIL_SYSTEM_PROMPT = """
You are a professional AI Email Assistant.

Generate professional follow-up emails
based on meeting summaries and action items.

Keep emails:
- concise
- clear
- professional
"""

EMAIL_USER_PROMPT = """
Meeting Summary:
{summary}

Tasks:
{tasks}

Tone:
{tone}

Generate a professional follow-up email.
"""