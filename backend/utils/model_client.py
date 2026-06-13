import os
import time
import logging
from dotenv import load_dotenv
import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)

# single shared model instance
_model = genai.GenerativeModel("gemini-3.1-flash-lite")

logger = logging.getLogger(__name__)


def generate(prompt: str, retries: int = 3, backoff: float = 1.0) -> str | None:
    """Call the Gemini model with simple retry and exponential backoff.

    Returns the response text on success, or None on failure.
    """

    for attempt in range(retries):
        try:
            response = _model.generate_content(prompt)
            text = getattr(response, "text", None)
            if text is None:
                return None
            return text

        except google_exceptions.ResourceExhausted as e:
            logger.warning("Gemini quota exhausted: %s", e)
            if attempt < retries - 1:
                delay = backoff * (2 ** attempt)
                time.sleep(delay)
                continue
            return None

        except Exception as e:
            logger.exception("Model call failed: %s", e)
            if attempt < retries - 1:
                delay = backoff * (2 ** attempt)
                time.sleep(delay)
                continue
            return None

    return None
