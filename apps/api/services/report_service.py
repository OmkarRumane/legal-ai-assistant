import uuid
from datetime import datetime
from langchain_openai import ChatOpenAI
from apps.api.models.report import LegalReport
from apps.api.services.analysis_service import AnalysisService
from apps.api.core.config import settings
from langchain_groq import ChatGroq



class ReportService:

    def __init__(self):
        self.analysis_service = AnalysisService()
        self.llm = ChatGroq(
                    model="qwen/qwen3-32b",
                    temperature=0,
                    max_tokens=None,
                    reasoning_format="parsed",
                    timeout=None,
                    max_retries=2,
                    api_key=settings.groq_api_key,
                )

    def generate_executive_summary(self, analysis_result: dict) -> str:
        prompt = f"""
You are a senior legal counsel.

Summarize the following contract analysis into an executive-ready overview:
- Key risks
- Critical obligations
- Compliance gaps

Keep it concise and professional.

ANALYSIS:
{analysis_result}
"""
        response = self.llm.invoke(prompt)
        return response.content

    def generate_report(self, query: str) -> LegalReport:
        analysis = self.analysis_service.run_full_analysis(query)
        summary = self.generate_executive_summary(analysis)

        return LegalReport(
            report_id=str(uuid.uuid4()),
            generated_at=datetime.utcnow(),
            query=query,
            risks=analysis["risks"],
            obligations=analysis["obligations"],
            compliance=analysis["compliance"],
            executive_summary=summary
        )