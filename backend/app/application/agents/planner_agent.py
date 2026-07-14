import json
import logging
from typing import Dict, Any
from app.application.agents.base_agent import BaseAgent
from app.application.interfaces.llm import ILLMService

logger = logging.getLogger(__name__)

class PlannerAgent(BaseAgent):
    def __init__(self, llm_service: ILLMService):
        super().__init__(
            name="Planner Agent",
            description="Analyzes complex prompts and breaks them down into sequential agent executions.",
            llm_service=llm_service
        )

    async def run(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Planner Agent executing...")
        
        system_prompt = (
            "You are the Lead Coordinator and Planner Agent in an Enterprise AI Platform.\n"
            "Your job is to read the user request and output a structured execution plan in JSON format.\n"
            "Analyze whether the query requires:\n"
            "- Retrieving document context ('rag_agent')\n"
            "- Running SQL analytical queries ('sql_agent')\n"
            "- Generating or explaining code blocks ('code_agent')\n"
            "- Writing or running python calculations/simulations ('python_agent')\n\n"
            "Return a JSON object containing a 'tasks' list, where each task has:\n"
            "1. 'id': integer\n"
            "2. 'agent': 'rag_agent' | 'sql_agent' | 'code_agent' | 'python_agent'\n"
            "3. 'description': detail of what this sub-task is.\n"
            "4. 'dependencies': list of task IDs that must complete first.\n\n"
            "Example JSON output:\n"
            "{\n"
            "  \"tasks\": [\n"
            "    {\"id\": 1, \"agent\": \"rag_agent\", \"description\": \"Retrieve details about Q3 margins\", \"dependencies\": []},\n"
            "    {\"id\": 2, \"agent\": \"python_agent\", \"description\": \"Calculate margin variance percentage\", \"dependencies\": [1]}\n"
            "  ]\n"
            "}\n"
            "Output ONLY valid JSON. No markdown wrappers like ```json."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Create an execution plan for: '{query}'"}
        ]

        response = await self.llm_service.generate_response(messages)
        
        plan = {"tasks": []}
        try:
            cleaned_response = response.strip()
            if cleaned_response.startswith("```"):
                lines = cleaned_response.splitlines()
                if lines[0].startswith("```json") or lines[0].startswith("```"):
                    lines = lines[1:-1]
                cleaned_response = "\n".join(lines)
            
            plan = json.loads(cleaned_response)
        except Exception as e:
            logger.warning(f"Planner Agent failed to output valid JSON: {e}. Output was: {response}")
            if any(word in query.lower() for word in ["calculate", "run code", "plot", "math"]):
                plan = {"tasks": [{"id": 1, "agent": "python_agent", "description": query, "dependencies": []}]}
            elif any(word in query.lower() for word in ["sql", "database", "table", "users", "query"]):
                plan = {"tasks": [{"id": 1, "agent": "sql_agent", "description": query, "dependencies": []}]}
            else:
                plan = {"tasks": [{"id": 1, "agent": "rag_agent", "description": query, "dependencies": []}]}

        return {
            "agent_name": self.name,
            "status": "success",
            "output": f"Planning complete. Generated {len(plan['tasks'])} tasks.",
            "artifacts": plan
        }