import json

import streamlit as st
from components.analysis_view import (
    run_review,
    show_playbook,
    show_profile_and_summary,
    show_table,
)
from components.report_markdown import build_markdown_report

st.header("📊 Contract Review Report")
st.caption("Executive summary and full findings for one contract, ready to download and share.")

document_id = st.text_input(
    "Document ID",
    value=st.session_state.get("last_document_id", ""),
    help="Filled in automatically after you upload a document on the Upload page.",
)

data = st.session_state.get("last_analysis")
if data and data.get("document_id") != document_id.strip():
    data = None

if st.button("Generate report", type="primary", disabled=not document_id.strip()):
    data = run_review(document_id.strip())
elif data:
    st.caption("Using the review you already ran. Click the button to run it again.")

if data:
    show_profile_and_summary(data)
    show_playbook(data, only_gaps=True)
    show_table(
        "⚠️ Top risks",
        [r for r in data["risks"] if r["risk_level"] in ("High", "Medium")],
        ["clause_id", "risk_level", "risk_type", "excerpt", "recommendation"],
    )
    show_table(
        "🧩 Missing clauses",
        data.get("missing_clauses", []),
        ["clause_name", "importance", "why_it_matters"],
    )

    name = (data.get("filename") or "contract").rsplit(".", 1)[0]
    col1, col2 = st.columns(2)
    col1.download_button(
        "⬇️ Download report (Markdown)",
        data=build_markdown_report(data),
        file_name=f"{name}_review.md",
        mime="text/markdown",
    )
    col2.download_button(
        "⬇️ Download data (JSON)",
        data=json.dumps(data, indent=2, ensure_ascii=False),
        file_name=f"{name}_review.json",
        mime="application/json",
    )
