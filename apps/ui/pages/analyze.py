import streamlit as st
import requests

API_URL = "http://localhost:8000/api/v1"

st.header("🔍 Contract Analysis")

query = st.text_input(
    "Ask a legal question",
    placeholder="e.g. Identify risk clauses and termination liabilities"
)

if st.button("Run Analysis"):
    if not query:
        st.warning("Please enter a query")
    else:
        with st.spinner("Analyzing contract..."):
            response = requests.post(
                f"{API_URL}/analysis",
                json={"query": query}
            )

        if response.status_code == 200:
            data = response.json()

            st.subheader("⚠️ Risks")
            st.code(data["risks"], language="json")

            st.subheader("📅 Obligations")
            st.code(data["obligations"], language="json")

            st.subheader("📜 Compliance")
            st.code(data["compliance"], language="json")
        else:
            st.error(response.text)
