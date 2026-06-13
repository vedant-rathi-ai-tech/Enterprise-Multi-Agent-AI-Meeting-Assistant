import google.generativeai as genai
from utils.model_client import generate as model_generate
from dotenv import load_dotenv
import os

from langchain_core.prompts import ChatPromptTemplate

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
        """
        You are a professional AI Meeting Assistant.

        Your responsibilities:
        - summarize meetings
        - identify action items
        - detect blockers
        - generate concise outputs
        """
    ),
    (
        "user",
        """
        Analyze this meeting transcript:

        {transcript}

        Generate:
        1. Meeting Summary
        2. Key Discussion Points
        3. Decisions Taken
        4. Action Items
        5. Blockers
        6. Next Steps
        """
    )
])

def summarize_meeting(transcript: str):

    messages = prompt_template.format_messages(
        transcript=transcript
    )

    final_prompt = "\n".join(
        [msg.content for msg in messages]
    )

    response_text = model_generate(final_prompt)

    return response_text or ""