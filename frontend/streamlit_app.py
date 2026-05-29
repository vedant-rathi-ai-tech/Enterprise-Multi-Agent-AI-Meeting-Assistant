import streamlit as st
import requests
import pandas as pd

st.set_page_config(
    page_title="AI Meeting Assistant",
    layout="wide"
)

def parse_response(response):
    try:
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as exc:
        st.error(f"API request failed: {exc} | Response: {response.text}")
    except ValueError:
        st.error(f"Invalid JSON response from backend. Response text:\n{response.text}")
    except requests.exceptions.RequestException as exc:
        st.error(f"Request failed: {exc}")
    return None

st.title("🤖 Multi-Agent AI Meeting Assistant")

input_type = st.radio(
    "Choose Input Type",
    [
        "Text Transcript",
        "Audio Recording",
        "Image/Screenshot"
    ]
)

tone = st.selectbox(
    "Select Email Tone",
    [
        "professional",
        "friendly",
        "concise"
    ]
)

if input_type == "Text Transcript":

    uploaded_file = st.file_uploader(
        "Upload Transcript",
        type=["txt"]
    )

    if uploaded_file:

        content = uploaded_file.read().decode("utf-8")

        st.subheader("📄 Transcript")

        st.text_area(
            "Meeting Content",
            content,
            height=250
        )

        if st.button("Analyze Meeting"):

            with st.spinner("AI Agents Working..."):

                response = requests.post(
                    "http://127.0.0.1:8000/analyze",
                    json={
                        "transcript": content,
                        "tone": tone
                    }
                )

                data = parse_response(response)
                if data is None:
                    st.stop()

                st.subheader("📋 Meeting Summary")

                st.markdown(data["summary"])

                st.subheader("✅ Extracted Tasks")

                tasks_df = pd.DataFrame(
                    data["tasks"]
                )

                st.dataframe(
                    tasks_df,
                    use_container_width=True
                )

                st.subheader("📧 Follow-up Email")

                st.markdown(data["email"])

                st.subheader("⏰ AI Reminders")

                st.markdown(data["reminders"])

if input_type == "Audio Recording":

    audio_file = st.file_uploader(
        "Upload Audio File",
        type=["mp3", "wav", "m4a"]
    )

    if audio_file:

        st.audio(audio_file)

        if st.button("Analyze Audio Meeting"):

            with st.spinner(
                "Transcribing and analyzing audio..."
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
                    "http://127.0.0.1:8000/analyze-audio",
                    files=files,
                    data=data
                )

                result = parse_response(response)
                if result is None:
                    st.stop()

                st.subheader("📝 Transcribed Transcript")

                st.text_area(
                    "Transcript",
                    result["transcript"],
                    height=250
                )

                st.subheader("📋 Meeting Summary")

                st.markdown(result["summary"])

                st.subheader("✅ Extracted Tasks")

                tasks_df = pd.DataFrame(
                    result["tasks"]
                )

                st.dataframe(
                    tasks_df,
                    use_container_width=True
                )

                st.subheader("📧 Follow-up Email")

                st.markdown(result["email"])

                st.subheader("⏰ AI Reminders")

                st.markdown(result["reminders"])

if input_type == "Image/Screenshot":

    image_file = st.file_uploader(
        "Upload Screenshot/Image",
        type=["png", "jpg", "jpeg"]
    )

    if image_file:

        st.image(
            image_file,
            caption="Uploaded Screenshot",
            use_container_width=True
        )

        if st.button("Analyze Screenshot"):

            with st.spinner(
                "Extracting text and analyzing..."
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
                    "http://127.0.0.1:8000/analyze-image",
                    files=files,
                    data=data
                )

                result = response.json()

                st.subheader("📝 Extracted OCR Text")

                st.text_area(
                    "OCR Output",
                    result["extracted_text"],
                    height=250
                )

                st.subheader("📋 Meeting Summary")

                st.markdown(result["summary"])

                st.subheader("✅ Extracted Tasks")

                tasks_df = pd.DataFrame(
                    result["tasks"]
                )

                st.dataframe(
                    tasks_df,
                    use_container_width=True
                )

                st.subheader("📧 Follow-up Email")

                st.markdown(result["email"])

                st.subheader("⏰ AI Reminders")

                st.markdown(result["reminders"])
st.divider()

st.header("🔍 Search Previous Meetings")

search_query = st.text_input(
    "Search meeting memory"
)

if st.button("Search Meetings"):

    with st.spinner(
        "Searching meeting memory..."
    ):

        response = requests.get(
            "http://127.0.0.1:8000/search-meetings",
            params={
                "query": search_query
            }
        )

        data = response.json()

        st.subheader("📚 Similar Meetings")

        for item in data["results"]:

            st.info(item)