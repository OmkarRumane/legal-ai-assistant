from apps.api.ai.agents.base_agent import BaseLegalAgent
from apps.api.ai.prompts.compliance_prompts import COMPLIANCE_PROMPT


class ComplianceAgent(BaseLegalAgent):

    def analyze(self, query: str):
        context = self.retrieve_context(query)

        response = self.llm.invoke(
            COMPLIANCE_PROMPT.format(context=context)
        )

        return response.content
