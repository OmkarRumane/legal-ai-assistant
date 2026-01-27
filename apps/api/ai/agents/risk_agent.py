from apps.api.ai.agents.base_agent import BaseLegalAgent
from apps.api.ai.prompts.risk_prompts import RISK_PROMPT


class RiskAgent(BaseLegalAgent):

    def analyze(self, query: str):
        context = self.retrieve_context(query)

        response = self.llm.invoke(
            RISK_PROMPT.format(context=context)
        )

        return response.content
