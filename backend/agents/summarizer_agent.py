import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash-lite"
)

def summarize_meeting(transcript: str):

    prompt = f"""
    You are an AI Meeting Assistant.

    Analyze the meeting transcript and generate:

    1. Meeting Summary
    2. Key Discussion Points
    3. Decisions Taken
    4. Action Items
    5. Blockers
    6. Next Steps

    Keep response professional and concise.

    Meeting Transcript:
    {transcript}
    """

    response = model.generate_content(
        prompt
    )

    return response.text