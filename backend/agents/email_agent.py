import google.generativeai as genai
from dotenv import load_dotenv
import os

from langchain_core.prompts import ChatPromptTemplate

from prompts.email_prompt import (
    EMAIL_SYSTEM_PROMPT,
    EMAIL_USER_PROMPT
)

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash-lite"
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

def generate_followup_email(
    summary: str,
    tasks: list,
    tone: str
):

    messages = prompt_template.format_messages(
        summary=summary,
        tasks=tasks,
        tone=tone
    )

    final_prompt = "\n".join(
        [msg.content for msg in messages]
    )

    response = model.generate_content(
        final_prompt
    )

    return response.text