import streamlit as st
import requests

st.set_page_config(
    page_title="AI Meeting Assistant",
    layout="wide"
)

st.title("🤖 AI Meeting Assistant")

st.write("Upload meeting transcript and generate AI summary.")

uploaded_file = st.file_uploader(
    "Upload Transcript File",
    type=["txt"]
)

if uploaded_file:

    content = uploaded_file.read().decode("utf-8")

    st.subheader("Uploaded Transcript")

    st.text_area(
        "Transcript Content",
        content,
        height=250
    )

    if st.button("Generate AI Summary"):

        with st.spinner("Generating summary..."):

            try:

                response = requests.post(
                    "http://127.0.0.1:8000/summarize",
                    json={
                        "transcript": content
                    }
                )

                data = response.json()

                st.subheader("📋 AI Meeting Summary")

                st.markdown(data["summary"])

            except Exception as e:

                st.error(f"Error: {e}")