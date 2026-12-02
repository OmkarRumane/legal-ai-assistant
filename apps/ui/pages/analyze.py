import requests
import streamlit as st
from components.analysis_view import run_review, show_analysis

API_URL = "http://localhost:8000/api/v1"

st.header("🔍 Contract Analysis")

# --- Full clause-by-clause review (agent pipeline) ---------------------------------
st.subheader("📑 Full contract review")
st.caption(
    "The contract is classified, then every clause is reviewed by the risk, obligation and "
    "compliance agents in parallel, missing clauses are flagged, findings whose quotes can't be "
    "found in the contract are removed, and an executive summary is written."
)

document_id = st.text_input(
    "Document ID",
    value=st.session_state.get("last_document_id", ""),
    help="Filled in automatically after you upload a document on the Upload page.",
)
if st.session_state.get("last_document_name"):
    st.caption(f"Last uploaded: {st.session_state['last_document_name']}")


if st.button("Review whole contract", type="primary"):
    if not document_id.strip():
        st.warning("Upload a document first or paste its document ID.")
    else:
        data = run_review(document_id.strip())
        if data:
            show_analysis(data)
elif st.session_state.get("last_analysis", {}).get("document_id") == document_id.strip():
    st.caption("Showing the last review. Click the button to run it again.")
    show_analysis(st.session_state["last_analysis"])

st.divider()

# --- Question-based analysis (top matching chunks) ---------------------------------
st.subheader("💬 Ask a question")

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
