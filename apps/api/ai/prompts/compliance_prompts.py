COMPLIANCE_PROMPT = """
You are a legal compliance expert.

Analyze the text for:
- Regulatory obligations
- Compliance risks
- Missing mandatory clauses

Return JSON:
- regulation
- issue
- severity
- recommendation

TEXT:
{context}
"""
