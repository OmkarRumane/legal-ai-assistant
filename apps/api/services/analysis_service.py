from apps.api.ai.agents.risk_agent import RiskAgent
from apps.api.ai.agents.obligation_agent import ObligationAgent
from apps.api.ai.agents.compliance_agent import ComplianceAgent


class AnalysisService:

    def __init__(self):
        self.risk_agent = RiskAgent()
        self.obligation_agent = ObligationAgent()
        self.compliance_agent = ComplianceAgent()

    def run_full_analysis(self, query: str):
        return {
            "risks": self.risk_agent.analyze(query),
            "obligations": self.obligation_agent.analyze(query),
            "compliance": self.compliance_agent.analyze(query)
        }
