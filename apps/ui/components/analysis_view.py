"""Streamlit rendering for a ContractAnalysis API response, shared by the Analyze and Reports pages."""

import json

import pandas as pd
import requests
import streamlit as st
from components.report_markdown import md_escape

API_URL = "http://localhost:8000/api/v1"
RISK_ICON = {"High": "🔴", "Medium": "🟠", "Low": "🟢"}
PLAYBOOK_STATUS = {
    "meets": "✅ Meets",
    "fallback": "🟡 Fallback",
    "deviates": "❌ Deviates",
    "not_addressed": "⚪ Not addressed",
    "needs_review": "🔍 Needs review",
}


def run_review(document_id: str) -> dict | None:
    """Call the pipeline; store the result in session state so other pages can reuse it."""
    try:
        with st.spinner("Agents are reviewing every clause… this can take a minute or two."):
            response = requests.post(f"{API_URL}/analysis/documents/{document_id}", timeout=900)
    except requests.RequestException as exc:
        st.error(f"Could not reach the API at {API_URL}. Is it running? ({type(exc).__name__})")
        return None
    if response.status_code == 200:
        data = response.json()
        st.session_state["last_analysis"] = data
        return data
    if response.status_code == 404:
        st.error("Document not found. Upload it again on the Upload page.")
    elif response.status_code == 503:
        try:
            detail = response.json().get("detail")
        except ValueError:
            detail = None
        st.error(detail or "The analysis service is not configured.")
    else:
        st.error(response.text)
    return None


def create_redline(document_id: str) -> tuple[bytes, dict] | None:
    """Ask the API for a redlined Word file. Returns (docx bytes, stats) or None."""
    try:
        with st.spinner("Drafting tracked changes for each issue… this can take a minute."):
            response = requests.post(f"{API_URL}/redlines/documents/{document_id}", timeout=900)
    except requests.RequestException as exc:
        st.error(f"Could not reach the API at {API_URL}. Is it running? ({type(exc).__name__})")
        return None
    if response.status_code == 200:
        try:
            stats = json.loads(response.headers.get("X-Redline-Stats", "{}"))
        except ValueError:
            stats = {}
        return response.content, stats
    try:
        detail = response.json().get("detail")
    except ValueError:
        detail = None
    st.error(detail or response.text)
    return None


def show_table(title: str, rows: list[dict], columns: list[str]) -> None:
    st.markdown(f"#### {title} ({len(rows)})")
    if rows:
        frame = pd.DataFrame(rows)
        st.dataframe(frame[[c for c in columns if c in frame]], width="stretch", hide_index=True)
    else:
        st.write("None found.")


def show_profile_and_summary(data: dict) -> None:
    profile = data.get("profile")
    if profile:
        st.markdown(f"**{profile['contract_type']}**: {profile['summary']}")
        cols = st.columns(3)
        parties = ", ".join(f"{p['name']} ({p['role']})" for p in profile.get("parties", []))
        cols[0].markdown(f"**Parties**  \n{parties or 'not stated'}")
        cols[1].markdown(f"**Governing law**  \n{profile.get('governing_law') or 'not stated'}")
        cols[2].markdown(
            f"**Jurisdiction / seat**  \n{profile.get('jurisdiction') or 'not stated'}"
        )

    summary = data.get("executive_summary")
    if summary:
        level = summary["overall_risk"]
        st.markdown(f"### {RISK_ICON.get(level, '')} Overall risk: {md_escape(level)}")
        st.markdown(md_escape(summary["summary"]))
        if summary.get("key_actions"):
            st.markdown("**Key actions**")
            for i, action in enumerate(summary["key_actions"], 1):
                st.markdown(f"{i}. {md_escape(action)}")


def show_playbook(data: dict, only_gaps: bool = False) -> None:
    findings = data.get("playbook") or []
    if not findings:
        return
    counts = {s: sum(f["status"] == s for f in findings) for s in PLAYBOOK_STATUS}
    st.markdown(f"#### 📘 Playbook check: {md_escape(data.get('playbook_name') or 'playbook')}")
    st.caption(" · ".join(f"{label}: {counts[s]}" for s, label in PLAYBOOK_STATUS.items()))
    rows = [
        {**f, "status": PLAYBOOK_STATUS.get(f["status"], f["status"])}
        for f in findings
        if not only_gaps or f["status"] != "meets"
    ]
    if rows:
        columns = [
            "topic",
            "status",
            "severity",
            "clause_id",
            "excerpt",
            "explanation",
            "suggested_change",
        ]
        frame = pd.DataFrame(rows)
        st.dataframe(frame[[c for c in columns if c in frame]], width="stretch", hide_index=True)


def show_analysis(data: dict) -> None:
    st.success(
        f"Reviewed {data['clause_count']} clauses of {data.get('filename') or 'the document'}."
    )
    show_profile_and_summary(data)
    show_playbook(data)
    show_table(
        "⚠️ Risks",
        data["risks"],
        ["clause_id", "risk_level", "risk_type", "excerpt", "explanation", "recommendation"],
    )
    show_table(
        "🧩 Missing clauses",
        data.get("missing_clauses", []),
        ["clause_name", "importance", "why_it_matters", "suggested_wording"],
    )
    show_table(
        "📜 Compliance",
        data["compliance"],
        ["clause_id", "severity", "regulation", "issue", "recommendation", "excerpt"],
    )
    show_table(
        "📅 Obligations",
        data["obligations"],
        ["clause_id", "obligated_party", "obligation", "deadline", "penalty", "excerpt"],
    )
    if data.get("rejected"):
        with st.expander(f"🚫 {len(data['rejected'])} findings removed by the verifier"):
            st.dataframe(pd.DataFrame(data["rejected"]), width="stretch", hide_index=True)
    for error in data.get("errors", []):
        st.warning(md_escape(error))
