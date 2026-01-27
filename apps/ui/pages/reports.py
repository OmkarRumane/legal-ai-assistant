import streamlit as st
import requests
import json

API_URL = "http://localhost:8000/api/v1"

st.header("📊 Generate Risk & Compliance Report")

query = st.text_input(
    "Describe what you want analyzed",
    placeholder="Generate full risk and compliance report for the uploaded contract"
)

if st.button("Generate Report"):
    if not query:
        st.warning("Please enter a query")
    else:
        with st.spinner("Generating report..."):
            response = requests.post(
                f"{API_URL}/reports/generate",
                json={"query": query}
            )

        if response.status_code == 200:
            report = response.json()

            st.subheader("🧾 Executive Summary")
            st.write(report["executive_summary"])

            st.subheader("⚠️ Risks")
            st.code(report["risks"], language="json")

            st.subheader("📅 Obligations")
            st.code(report["obligations"], language="json")

            st.subheader("📜 Compliance")
            st.code(report["compliance"], language="json")

            st.download_button(
                "⬇️ Download JSON Report",
                data=json.dumps(report, indent=2),
                file_name="legal_risk_report.json",
                mime="application/json"
            )
        else:
            st.error(response.text)
