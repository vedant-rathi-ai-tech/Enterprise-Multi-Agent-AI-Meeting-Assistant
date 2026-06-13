import google.generativeai as genai
from utils.model_client import generate as model_generate
from dotenv import load_dotenv
import os

from langchain_core.prompts import ChatPromptTemplate

from prompts.reminder_prompt import (
    REMINDER_SYSTEM_PROMPT,
    REMINDER_USER_PROMPT
)

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

prompt_template = ChatPromptTemplate.from_messages([
    (
        "system",
        REMINDER_SYSTEM_PROMPT
    ),
    (
        "user",
        REMINDER_USER_PROMPT
    )
])

def generate_reminders(tasks: list):

    messages = prompt_template.format_messages(
        tasks=tasks
    )

    final_prompt = "\n".join(
        [msg.content for msg in messages]
    )

    response_text = model_generate(final_prompt)

    return response_text or ""