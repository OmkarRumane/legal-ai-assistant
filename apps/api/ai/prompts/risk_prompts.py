RISK_PROMPT = """
You are a senior legal risk analyst.

From the following contract excerpts, identify:
- High-risk clauses
- Ambiguous language
- Liability exposure
- Termination risks

Return output strictly in JSON with fields:
- clause_summary
- risk_type
- risk_level (Low/Medium/High)
- explanation

TEXT:
{context}
"""
