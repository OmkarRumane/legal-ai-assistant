import pandas as pd
import requests
import streamlit as st

API_URL = "http://localhost:8000/api/v1"

st.header("🔍 Contract Analysis")

# --- Full clause-by-clause review (agent pipeline) ---------------------------------
st.subheader("📑 Full contract review")
st.caption(
    "Every clause is reviewed by the risk, obligation and compliance agents in parallel. "
    "Findings whose quotes can't be found in the contract are removed."
)

document_id = st.text_input(
    "Document ID",
    value=st.session_state.get("last_document_id", ""),
    help="Filled in automatically after you upload a document on the Upload page.",
)
if st.session_state.get("last_document_name"):
    st.caption(f"Last uploaded: {st.session_state['last_document_name']}")


def show_findings(title: str, findings: list[dict], columns: list[str]) -> None:
    st.markdown(f"#### {title} ({len(findings)})")
    if findings:
        st.dataframe(pd.DataFrame(findings)[columns], use_container_width=True, hide_index=True)
    else:
        st.write("None found.")


if st.button("Review whole contract", type="primary"):
    if not document_id.strip():
        st.warning("Upload a document first or paste its document ID.")
    else:
        with st.spinner("Agents are reviewing every clause… this can take a minute."):
            response = requests.post(
                f"{API_URL}/analysis/documents/{document_id.strip()}", timeout=600
            )

        if response.status_code == 200:
            data = response.json()
            st.success(f"Reviewed {data['clause_count']} clauses of {data.get('filename') or 'the document'}.")

            show_findings(
                "⚠️ Risks",
                data["risks"],
                ["clause_id", "risk_level", "risk_type", "excerpt", "explanation", "recommendation"],
            )
            show_findings(
                "📅 Obligations",
                data["obligations"],
                ["clause_id", "obligated_party", "obligation", "deadline", "penalty", "excerpt"],
            )
            show_findings(
                "📜 Compliance",
                data["compliance"],
                ["clause_id", "severity", "regulation", "issue", "recommendation", "excerpt"],
            )

            if data["rejected"]:
                with st.expander(f"🚫 {len(data['rejected'])} findings removed by the verifier"):
                    st.dataframe(pd.DataFrame(data["rejected"]), use_container_width=True, hide_index=True)
            for error in data["errors"]:
                st.warning(error)
        elif response.status_code == 404:
            st.error("Document not found. Upload it again on the Upload page.")
        else:
            st.error(response.text)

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
