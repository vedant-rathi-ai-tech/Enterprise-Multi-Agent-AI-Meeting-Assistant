from services.rag_service import (
    store_meeting_context,
    search_similar_meetings
)

meeting_1 = """
Authentication service deployment failed.
QA testing delayed.
"""

meeting_2 = """
Client demo scheduled Thursday.
Frontend integration pending.
"""

store_meeting_context(meeting_1)
store_meeting_context(meeting_2)

results = search_similar_meetings(
    "authentication issue"
)

print(results)