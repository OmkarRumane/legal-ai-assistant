from apps.api.ai.agents.base_agent import BaseLegalAgent
from apps.api.ai.prompts.obligation_prompts import OBLIGATION_PROMPT


class ObligationAgent(BaseLegalAgent):

    def analyze(self, query: str):
        context = self.retrieve_context(query)

        response = self.llm.invoke(
            OBLIGATION_PROMPT.format(context=context)
        )

        return response.content
