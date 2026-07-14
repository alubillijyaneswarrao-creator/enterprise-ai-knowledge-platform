import re
import logging
from typing import Dict, Any
from app.application.agents.base_agent import BaseAgent
from app.application.interfaces.llm import ILLMService
from app.infrastructure.sandbox.python_sandbox import execute_code_securely

logger = logging.getLogger(__name__)

class PythonAgent(BaseAgent):
    def __init__(self, llm_service: ILLMService):
        super().__init__(
            name="Python Agent",
            description="Generates and executes numerical/statistical calculations securely inside a sandboxed environment.",
            llm_service=llm_service
        )

    async def run(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Python Agent starting code generation...")
        
        system_prompt = (
            "You are a Senior Python Developer.\n"
            "Your task is to write python code that solves the user's math or data parsing query.\n"
            "Guidelines:\n"
            "- Write code that prints output using print().\n"
            "- Use ONLY standard arithmetic, loops, lists, dicts, math, statistics, and json modules.\n"
            "- Do NOT import os, sys, subprocess, shutil, or other OS modules.\n"
            "- Output ONLY valid code inside ```python codeblocks."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Write script to solve: '{query}'"}
        ]

        llm_response = await self.llm_service.generate_response(messages)
        
        code_match = re.search(r"```python\s*(.*?)\s*```", llm_response, re.DOTALL | re.IGNORECASE)
        code_body = code_match.group(1).strip() if code_match else llm_response.strip()

        logger.info(f"Executing sandboxed python script...")
        result = execute_code_securely(code_body)
        
        if not result["success"]:
            return {
                "agent_name": self.name,
                "status": "failed",
                "output": f"Code generation completed, but runtime execution failed.\n\nError details:\n{result['error']}",
                "artifacts": {"code": code_body, "stderr": result["error"]}
            }
            
        return {
            "agent_name": self.name,
            "status": "success",
            "output": f"Code executed successfully.\n\nOutput log:\n```\n{result['output']}\n```",
            "artifacts": {"code": code_body, "stdout": result["output"]}
        }