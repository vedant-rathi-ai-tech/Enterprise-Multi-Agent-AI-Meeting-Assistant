import streamlit as st
import requests
import pandas as pd

st.set_page_config(
    page_title="AI Meeting Assistant",
    layout="wide"
)

st.title("🤖 AI Meeting Assistant")

uploaded_file = st.file_uploader(
    "Upload Meeting Transcript",
    type=["txt"]
)

if uploaded_file:

    content = uploaded_file.read().decode("utf-8")

    st.subheader("Transcript")

    st.text_area(
        "Meeting Content",
        content,
        height=250
    )

    if st.button("Analyze Meeting"):

        with st.spinner("Analyzing meeting..."):

            response = requests.post(
                "http://127.0.0.1:8000/analyze",
                json={
                    "transcript": content
                }
            )

            data = response.json()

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