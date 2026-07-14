import logging
from typing import Dict, Any
from app.application.agents.base_agent import BaseAgent
from app.application.interfaces.llm import ILLMService

logger = logging.getLogger(__name__)

class CodeAgent(BaseAgent):
    def __init__(self, llm_service: ILLMService):
        super().__init__(
            name="Code Agent",
            description="Generates production-grade scripts, files, configs, and architectural code.",
            llm_service=llm_service
        )

    async def run(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Code Agent generating code solution...")
        
        system_prompt = (
            "You are a Staff Software Engineer at Google.\n"
            "Generate production-grade, highly-commented, optimized code blocks in response to the user query.\n"
            "Format your response with appropriate markdown language syntax codeblocks.\n"
            "Explain architectural decisions, edge cases handled, and design patterns utilized in your solution."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]

        response = await self.llm_service.generate_response(messages)
        
        return {
            "agent_name": self.name,
            "status": "success",
            "output": response
        }