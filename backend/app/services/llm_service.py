from typing import List, Dict, Optional
import httpx
from app.core.config import (
    LLM_PROVIDER, OLLAMA_BASE_URL, OLLAMA_LLM_MODEL,
    DASHSCOPE_API_KEY, DASHSCOPE_BASE_URL, DASHSCOPE_LLM_MODEL
)


class LLMService:
    def __init__(self):
        self.provider = LLM_PROVIDER

    async def chat_stream(self, messages: List[Dict[str, str]], **kwargs):
        if self.provider == "dashscope":
            async for chunk in self._dashscope_chat_stream(messages, **kwargs):
                yield chunk
        else:
            async for chunk in self._ollama_chat_stream(messages, **kwargs):
                yield chunk

    async def _ollama_chat_stream(self, messages: List[Dict[str, str]], **kwargs):
        async with httpx.AsyncClient(timeout=300.0) as client:
            async with client.stream(
                "POST",
                f"{OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": kwargs.get("model", OLLAMA_LLM_MODEL),
                    "messages": messages,
                    "stream": True,
                },
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    try:
                        import json
                        chunk = json.loads(line)
                        if chunk.get("done"):
                            break
                        content = chunk.get("message", {}).get("content", "")
                        if content:
                            yield content
                    except json.JSONDecodeError:
                        continue

    async def _dashscope_chat_stream(self, messages: List[Dict[str, str]], **kwargs):
        import json
        async with httpx.AsyncClient(timeout=300.0) as client:
            async with client.stream(
                "POST",
                "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": kwargs.get("model", DASHSCOPE_LLM_MODEL),
                    "messages": messages,
                    "stream": True,
                    "stream_options": {"include_usage": False},
                },
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line or not line.startswith("data: "):
                        continue
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            yield content
                    except json.JSONDecodeError:
                        continue


llm_service = LLMService()
