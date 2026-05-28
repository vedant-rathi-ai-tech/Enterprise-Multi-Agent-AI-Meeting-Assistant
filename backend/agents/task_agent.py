import google.generativeai as genai
from dotenv import load_dotenv
import os
import json

from langchain_core.prompts import ChatPromptTemplate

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
        """
        You are an AI Task Extraction Assistant.

        Extract all tasks from the meeting transcript.

        Return ONLY valid JSON.

        JSON format:
        [
            {{
                "task": "...",
                "owner": "...",
                "deadline": "...",
                "priority": "High/Medium/Low"
            }}
        ]
        """
    ),
    (
        "user",
        """
        Meeting Transcript:

        {transcript}
        """
    )
])

def extract_tasks(script: str):

    messages = prompt_template.format_messages(
        transcript = script
    )

    final_prompt = "\n".join(
        [msg.content for msg in messages]
    )

    response = model.generate_content(
        final_prompt
    )

    response_text = response.text.strip()

    response_text = response_text.replace(
        "```json",
        ""
    ).replace(
        "```",
        ""
    )

    tasks = json.loads(response_text)

    return tasks