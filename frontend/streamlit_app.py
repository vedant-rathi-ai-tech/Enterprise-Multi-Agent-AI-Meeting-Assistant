import streamlit as st

st.set_page_config(
    page_title="AI Meeting Assistant",
    layout="wide"
)

st.title("🤖 AI Meeting Assistant")

st.write("Welcome to your Multi-Agent AI Assistant")

uploaded_file = st.file_uploader(
    "Upload meeting transcript",
    type=["txt"]
)

if uploaded_file:
    content = uploaded_file.read().decode("utf-8")

    st.subheader("Uploaded Transcript")

    st.text_area(
        "Transcript Content",
        content,
        height=300
    )