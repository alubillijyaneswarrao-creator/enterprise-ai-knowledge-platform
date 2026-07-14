import time
import logging
from typing import Dict, Any, List
from app.application.agents.base_agent import BaseAgent
from app.application.interfaces.llm import ILLMService
from app.application.agents.planner_agent import PlannerAgent
from app.application.agents.rag_agent import RAGAgent
from app.application.agents.sql_agent import SQLAgent
from app.application.agents.python_agent import PythonAgent
from app.application.agents.code_agent import CodeAgent

logger = logging.getLogger(__name__)

class ManagerAgent(BaseAgent):
    def __init__(
        self,
        llm_service: ILLMService,
        planner_agent: PlannerAgent,
        rag_agent: RAGAgent,
        sql_agent: SQLAgent,
        python_agent: PythonAgent,
        code_agent: CodeAgent
    ):
        super().__init__(
            name="Manager Coordinator Agent",
            description="Coordinates execution of specialized subagents, aggregate outputs, and resolves user tasks.",
            llm_service=llm_service
        )
        self.planner_agent = planner_agent
        self.rag_agent = rag_agent
        self.sql_agent = sql_agent
        self.python_agent = python_agent
        self.code_agent = code_agent

    async def run(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        start_time = time.time()
        logger.info(f"Manager Coordinator starting for query: '{query}'")
        
        plan_result = await self.planner_agent.run(query, context)
        plan = plan_result["artifacts"]
        tasks = plan.get("tasks", [])
        
        logger.info(f"Planned tasks to execute: {[t.get('agent') for t in tasks]}")
        
        results = {}
        citations = []
        artifacts_aggregated = {}
        
        for task in tasks:
            task_id = task["id"]
            agent_key = task["agent"]
            task_desc = task["description"]
            
            logger.info(f"Running Subtask {task_id}: {agent_key} - '{task_desc}'")
            
            agent: BaseAgent = self.rag_agent
            if agent_key == "sql_agent":
                agent = self.sql_agent
            elif agent_key == "python_agent":
                agent = self.python_agent
            elif agent_key == "code_agent":
                agent = self.code_agent
            else:
                agent = self.rag_agent
                
            task_context = {
                "previous_results": results,
                "user_query": query,
                "task_description": task_desc
            }
            
            sub_res = await agent.run(task_desc, task_context)
            results[task_id] = sub_res
            
            if "citations" in sub_res and sub_res["citations"]:
                citations.extend(sub_res["citations"])
                
            if "artifacts" in sub_res and sub_res["artifacts"]:
                artifacts_aggregated[f"task_{task_id}_{agent_key}"] = sub_res["artifacts"]

        summary_of_runs = ""
        for tid, res in results.items():
            summary_of_runs += f"--- Task {tid} ({res['agent_name']}) Output:\n{res['output']}\n\n"
            
        final_prompt = (
            "You are the Enterprise Lead Coordinator AI.\n"
            "You have executed several subagents to answer the user query.\n"
            f"User Original Query: {query}\n\n"
            f"Execution Results:\n{summary_of_runs}\n"
            "Your task is to compile a single comprehensive, executive-level final answer in Markdown.\n"
            "- Integrate outputs seamlessly.\n"
            "- If citations exist, retain or format them neatly.\n"
            "- Maintain professional corporate terminology.\n"
            "- Do not show planning details or step IDs in your final text, just write a solid direct report."
        )
        
        final_response = await self.llm_service.generate_response([
            {"role": "system", "content": "Format detailed enterprise reports in Markdown."},
            {"role": "user", "content": final_prompt}
        ])
        
        total_latency = int((time.time() - start_time) * 1000)
        
        mock_tokens = len(query.split()) + len(final_response.split()) + 500
        mock_cost = (mock_tokens / 1000) * 0.002
        
        return {
            "agent_name": self.name,
            "status": "success",
            "output": final_response,
            "citations": citations,
            "artifacts": {
                "runs": results,
                "aggregated": artifacts_aggregated,
                "latency_ms": total_latency,
                "token_count": mock_tokens,
                "cost": mock_cost
            }
        }