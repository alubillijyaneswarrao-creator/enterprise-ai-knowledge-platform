from abc import ABC, abstractmethod
from typing import Dict, Any, List
from app.application.interfaces.llm import ILLMService

class BaseAgent(ABC):
    def __init__(self, name: str, description: str, llm_service: ILLMService):
        self.name = name
        self.description = description
        self.llm_service = llm_service

    @abstractmethod
    async def run(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        
        pass