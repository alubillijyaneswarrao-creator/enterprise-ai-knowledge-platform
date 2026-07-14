import logging
from typing import AsyncGenerator, List, Dict, Any, Optional
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
from app.application.interfaces.llm import ILLMService
from app.core.config import settings

logger = logging.getLogger(__name__)

class LLMService(ILLMService):
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        self.use_openai = False
        self.use_anthropic = False

        if settings.OPENAI_API_KEY and not settings.OPENAI_API_KEY.startswith("sk-proj-mock"):
            self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.use_openai = True
            logger.info("LLM Service: OpenAI Provider enabled.")
            
        if settings.ANTHROPIC_API_KEY and not settings.ANTHROPIC_API_KEY.startswith("sk-ant-mock"):
            self.anthropic_client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
            self.use_anthropic = True
            logger.info("LLM Service: Anthropic Provider enabled.")

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> str:
        
        if self.use_openai and self.openai_client:
            try:
                target_model = model or "gpt-4o-mini"
                response = await self.openai_client.chat.completions.create(
                    model=target_model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content or ""
            except Exception as e:
                logger.error(f"OpenAI completion failed: {e}. Trying Anthropic/Local.")

        if self.use_anthropic and self.anthropic_client:
            try:
                target_model = model or "claude-3-5-sonnet-20240620"
                system_msg = ""
                user_messages = []
                for msg in messages:
                    if msg["role"] == "system":
                        system_msg = msg["content"]
                    else:
                        user_messages.append({"role": msg["role"], "content": msg["content"]})
                        
                response = await self.anthropic_client.messages.create(
                    model=target_model,
                    max_tokens=max_tokens,
                    system=system_msg if system_msg else None,
                    messages=user_messages,
                    temperature=temperature
                )
                return response.content[0].text or ""
            except Exception as e:
                logger.error(f"Anthropic completion failed: {e}. Trying Local.")

        try:
            import httpx
            target_model = model or "llama3"
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/chat",
                    json={
                        "model": target_model,
                        "messages": messages,
                        "options": {"temperature": temperature},
                        "stream": False
                    }
                )
                if response.status_code == 200:
                    return response.json()["message"]["content"]
        except Exception as e:
            logger.warning(f"Ollama local LLM failed: {e}. Falling back to Developer Mock LLM responses.")

        last_user_msg = messages[-1]["content"] if messages else ""
        return f"[Mock Enterprise LLM Response]\nBased on your query: '{last_user_msg[:60]}...', here is a simulated response generated from the mock engine. In production, connect an active OpenAI or Anthropic API key to see true completions."

    async def generate_stream(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> AsyncGenerator[str, None]:
        
        if self.use_openai and self.openai_client:
            try:
                target_model = model or "gpt-4o-mini"
                stream = await self.openai_client.chat.completions.create(
                    model=target_model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True
                )
                async for chunk in stream:
                    content = chunk.choices[0].delta.content or ""
                    if content:
                        yield content
                return
            except Exception as e:
                logger.error(f"OpenAI stream failed: {e}. Trying Anthropic/Local.")

        if self.use_anthropic and self.anthropic_client:
            try:
                target_model = model or "claude-3-5-sonnet-20240620"
                system_msg = ""
                user_messages = []
                for msg in messages:
                    if msg["role"] == "system":
                        system_msg = msg["content"]
                    else:
                        user_messages.append({"role": msg["role"], "content": msg["content"]})
                        
                stream = await self.anthropic_client.messages.create(
                    model=target_model,
                    max_tokens=max_tokens,
                    system=system_msg if system_msg else None,
                    messages=user_messages,
                    temperature=temperature,
                    stream=True
                )
                async for event in stream:
                    if event.type == "content_block_delta":
                        yield event.delta.text
                return
            except Exception as e:
                logger.error(f"Anthropic stream failed: {e}. Trying Local.")

        try:
            import httpx
            import json
            target_model = model or "llama3"
            async with httpx.AsyncClient(timeout=30.0) as client:
                async with client.stream(
                    "POST",
                    f"{settings.OLLAMA_BASE_URL}/api/chat",
                    json={
                        "model": target_model,
                        "messages": messages,
                        "options": {"temperature": temperature},
                        "stream": True
                    }
                ) as response:
                    if response.status_code == 200:
                        async for line in response.aiter_lines():
                            if line:
                                data = json.loads(line)
                                content = data.get("message", {}).get("content", "")
                                if content:
                                    yield content
                        return
        except Exception as e:
            logger.warning(f"Ollama stream failed: {e}. Streaming Mock Response.")

        mock_response = f"[Mock Enterprise Streaming Response]\nReceived query. Processing... \nDone! Here is the data output. In production, configure API Keys in `.env` to stream responses in real-time."
        for word in mock_response.split(" "):
            import asyncio
            await asyncio.sleep(0.05)
            yield word + " "