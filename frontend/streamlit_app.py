import streamlit as st
import requests
import pandas as pd
from streamlit_option_menu import option_menu
import streamlit_shadcn_ui as ui

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.set_page_config(
    page_title="AI Meeting Assistant",
    layout="wide"
)

st.markdown("""
<style>

.page-title {
    font-size: 2rem;
    font-weight: 600;
    font-family: Inter, sans-serif;
    letter-spacing: -0.03em;
    margin-bottom: 1rem;
}

</style>
""", unsafe_allow_html=True)

BACKEND_URL = "http://127.0.0.1:8000"


def parse_response(response):
    try:
        response.raise_for_status()
        return response.json()

    except requests.exceptions.HTTPError as exc:
        st.error(
            f"API request failed: {exc}\n{response.text}"
        )

    except ValueError:
        st.error(
            f"Invalid JSON response:\n{response.text}"
        )

    except requests.exceptions.RequestException as exc:
        st.error(
            f"Request failed: {exc}"
        )

    return None


# --------------------------------------------------
# Session State
# --------------------------------------------------

if "transcript" not in st.session_state:
    st.session_state.transcript = ""

if "summary" not in st.session_state:
    st.session_state.summary = ""

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "email" not in st.session_state:
    st.session_state.email = ""

if "reminders" not in st.session_state:
    st.session_state.reminders = ""

if "active_view" not in st.session_state:
    st.session_state.active_view = None


def reset_meeting_state():

    st.session_state.transcript = ""
    st.session_state.summary = ""
    st.session_state.tasks = []
    st.session_state.email = ""
    st.session_state.reminders = ""
    st.session_state.active_view = None

# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    page = option_menu(
        menu_title=None,
        options=[
            "Upload Meeting",
            "Search Meetings",
            "Tasks",
            "Agent Chat"
        ],
        default_index=0
    )




# --------------------------------------------------
# Upload Meeting Page
# --------------------------------------------------

if page == "Upload Meeting":

    st.markdown("<div class='page-title'>Upload Meeting</div>", unsafe_allow_html=True)

    tone = st.selectbox(
        "Email Tone",
        [
            "professional",
            "friendly",
            "concise"
        ]
    )

    input_type = st.radio(
        "Choose Input Type",
        [
            "Text Transcript",
            "Audio Recording",
            "Image/Screenshot"
        ]
    )

    # ---------------------------------------
    # TEXT
    # ---------------------------------------

    if input_type == "Text Transcript":

        uploaded_file = st.file_uploader(
            "Upload Transcript",
            type=["txt"]
        )

        if uploaded_file:

            content = uploaded_file.read().decode(
                "utf-8"
            )

            st.text_area(
                "Transcript",
                content,
                height=250
            )

            if st.button(
                "Process Meeting"
            ):

                with st.spinner(
                    "Processing..."
                ):

                    response = requests.post(
                        f"{BACKEND_URL}/analyze",
                        json={
                            "transcript": content,
                            "tone": tone
                        }
                    )

                    result = parse_response(
                        response
                    )

                    if result:

                        reset_meeting_state()

                        st.session_state.transcript = (
                            result["transcript"]
                        )

                        st.session_state.tasks = (
                            result["tasks"]
                        )

                        st.success(
                            "Meeting processed successfully."
                        )

    # ---------------------------------------
    # AUDIO
    # ---------------------------------------

    elif input_type == "Audio Recording":

        audio_file = st.file_uploader(
            "Upload Audio",
            type=[
                "mp3",
                "wav",
                "m4a"
            ]
        )

        if audio_file:

            st.audio(audio_file)

            if st.button(
                "Process Audio"
            ):

                files = {
                    "audio": (
                        audio_file.name,
                        audio_file,
                        audio_file.type
                    )
                }

                data = {
                    "tone": tone
                }

                response = requests.post(
                    f"{BACKEND_URL}/analyze-audio",
                    files=files,
                    data=data
                )

                result = parse_response(
                    response
                )

                if result:

                    reset_meeting_state()

                    st.session_state.transcript = (
                        result["transcript"]
                    )

                    st.session_state.tasks = (
                        result["tasks"]
                    )

                    st.success(
                        "Audio processed successfully."
                    )

    # ---------------------------------------
    # IMAGE
    # ---------------------------------------

    elif input_type == "Image/Screenshot":

        image_file = st.file_uploader(
            "Upload Image",
            type=[
                "png",
                "jpg",
                "jpeg"
            ]
        )

        if image_file:

            st.image(
                image_file,
                use_container_width=True
            )

            if st.button(
                "Process Image"
            ):

                files = {
                    "image": (
                        image_file.name,
                        image_file,
                        image_file.type
                    )
                }

                data = {
                    "tone": tone
                }

                response = requests.post(
                    f"{BACKEND_URL}/analyze-image",
                    files=files,
                    data=data
                )

                result = parse_response(
                    response
                )

                if result:

                    reset_meeting_state()

                    st.session_state.transcript = (
                        result["extracted_text"]
                    )

                    st.session_state.tasks = (
                        result["tasks"]
                    )

                    st.success(
                        "Image processed successfully."
                    )

    st.divider()

    if st.session_state.transcript:

       with st.expander(
        "View Current Transcript"
       ):

          st.text_area(
            "",
            st.session_state.transcript,
            height=250,
            disabled=True
          )

    st.subheader(
        "Meeting Actions"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        if ui.button(text = "Show Tasks", key = "tasks_button", variant = "outline"):
            st.session_state.show_tasks = True
            st.session_state.active_view = ("tasks")
    
    with col2:
        
        if ui.button(
            text = "Generate Summary",
            key = "summary_button",
            variant ="outline"
        ):
            if not st.session_state.transcript:

                st.warning(
                    "Please process meeting first"
                )
            else :
                
                if not st.session_state.summary:

                    response = requests.post(
                        f"{BACKEND_URL}/generate-summary",
                        json={
                            "transcript":
                            st.session_state.transcript
                        }
                    )

                    result = parse_response(
                        response
                    )

                    if result:

                        st.session_state.summary = (
                            result["summary"]
                            )
                st.session_state.active_view = ("summary")       

    with col3:

        if ui.button(
            text = "Generate Email",
            key = "email_button",
            variant = "outline"
        ):
            if not st.session_state.transcript:

                st.warning(
                    "Please process meeting first"
                )
            
            else :
                if not st.session_state.email:

                    if not st.session_state.summary:

                        response = requests.post(
                            f"{BACKEND_URL}/generate-summary",
                            json={
                                "transcript":
                                st.session_state.transcript
                            }
                        ) 

                        summary_result = parse_response(
                            response
                        )

                        if summary_result:

                            st.session_state.summary = (
                                summary_result["summary"]
                            )

                    if not st.session_state.summary:
                        st.error('Unable to generate summary.')
                        st.stop()        

                    response = requests.post(
                        f"{BACKEND_URL}/generate-email",
                        json={
                            "summary":
                            st.session_state.summary,
                            "tone": tone
                        }
                    )

                    result = parse_response(
                        response
                    )

                    if result:
                        st.session_state.email = (
                            result["email"]
                        )
                st.session_state.active_view = ("email")
    with col4:

        if ui.button(
            text = "Set Reminders",
            key = "reminders_button",
            variant = "outline"
        ):
            if not st.session_state.transcript:

                st.warning(
                    "Please process meeting first"
                )
            
            else :
                if not st.session_state.reminders:

                    response = requests.post(
                        f"{BACKEND_URL}/generate-reminders",
                        json={
                            "transcript":
                            st.session_state.transcript
                        }
                    )

                    result = parse_response(
                        response
                    )

                    if result:
                        st.session_state.reminders = (
                            result["reminders"]
                        )
                st.session_state.active_view = ("reminders")

    with st.expander(
        "Summary",
        expanded = st.session_state.active_view == "summary"
    ):
    
        if st.session_state.summary:
            st.markdown(
                st.session_state.summary
            )   

    with st.expander(
        "Tasks",
        expanded = st.session_state.active_view == "tasks"
    ):    
    
        if st.session_state.tasks:

            st.dataframe(
                pd.DataFrame(
                    st.session_state.tasks
                )
                ,
                use_container_width=True
            )

    with st.expander(
        "Email",
        expanded = st.session_state.active_view == "email"
    ):

        if st.session_state.email:

            st.markdown(
                st.session_state.email
            )

    with st.expander(
        "Reminders",
        expanded = st.session_state.active_view == "reminders"
    ):

        if st.session_state.reminders:

            st.markdown(
                st.session_state.reminders
            )


# --------------------------------------------------
# Search Meetings
# --------------------------------------------------

elif page == "Search Meetings":

    st.markdown("<div class='page-title'>Search Previous Meetings</div>", unsafe_allow_html=True)


    query = st.text_input(
        "Search Query"
    )

    if st.button(
        "Search"
    ):

        response = requests.get(
            f"{BACKEND_URL}/search-meetings",
            params={
                "query": query
            }
        )

        result = parse_response(
            response
        )

        if result:

            for item in result[
                "results"
            ]:

                st.info(item)


# --------------------------------------------------
# Tasks
# --------------------------------------------------

elif page == "Tasks":

    st.markdown("<div class='page-title'>Task Dashboard</div>", unsafe_allow_html=True)

    response = requests.get(
        f"{BACKEND_URL}/tasks"
    )

    result = parse_response(
        response
    )

    if result:

        st.dataframe(
            pd.DataFrame(result),
            use_container_width=True
        )


# --------------------------------------------------
# Agent Chat
# --------------------------------------------------

elif page == "Agent Chat":

    st.markdown("<div class='page-title'>AI Agent Assistant</div>", unsafe_allow_html=True)
    st.markdown(
        "<p style='margin-top: 0.5rem; color: #555;'>Ask about meeting summaries, task management, or past meeting details and get a relevant response from the smart agent.</p>",
        unsafe_allow_html=True
    )
    col1, col2 = st.columns([5, 1])

    with col2:
        if st.button(
            "Clear Chat"
        ):
            st.session_state.chat_history = []
            st.rerun()  

    for message in st.session_state.chat_history:

        with st.chat_message(
            message["role"]
        ):
            st.markdown(
                message["content"]
            )

    user_query = st.chat_input(
        "Ask anything..."
    )

    if user_query:

        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": user_query
            }
        )

        with st.chat_message("user"):
            st.markdown(user_query)

        # First pass: ask backend which tool to run (and whether confirmation is required)
        with st.spinner("Thinking..."):
            response = requests.post(
                f"{BACKEND_URL}/agent",
                json={
                    "query": user_query,
                    "chat_history": st.session_state.chat_history,
                    "confirm_action": None,
                },
            )

        result = parse_response(response)

        if result:

            assistant_reply = result["final_answer"]

            st.session_state.chat_history.append(
                {
                    "role": "assistant",
                    "content": assistant_reply
                }
            )

            with st.chat_message(
                "assistant"
            ):
                st.markdown(
                    assistant_reply
                )

            with st.expander("Agent Details"):

                agent_name = result.get("selected_agent")
                st.write(f"**Agent Selected:** {agent_name}")

                selected_tool = result.get("selected_tool")

                if selected_tool:
                    st.write(f"**Tool Executed:** {selected_tool}")
                    st.subheader("Tool Parameters")
                    st.json(result.get("tool_parameters", {}))
                    st.subheader("Tool Result")
                    st.write(result.get("result", ""))
                else:
                    st.write("**No tool executed.**")
