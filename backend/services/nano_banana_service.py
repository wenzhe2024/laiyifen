"""
Nano Banana Pro服务封装
"""
import aiohttp
import logging
from typing import Optional
from .ai_base import AIServiceBase

logger = logging.getLogger(__name__)

class NanoBananaService(AIServiceBase):
    """Nano Banana Pro服务"""
    
    async def chat_completion(
        self,
        messages: list,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """聊天补全"""
        return await self._retry_request(
            self._chat_completion_impl,
            messages,
            temperature,
            max_tokens,
            **kwargs
        )
    
    async def _chat_completion_impl(
        self,
        messages: list,
        temperature: float,
        max_tokens: Optional[int],
        **kwargs
    ) -> str:
        """实际的聊天补全实现"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        payload.update(kwargs)
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Nano Banana API error: {error_text}")
                
                result = await response.json()
                return result['choices'][0]['message']['content']
    
    async def generate_text(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """文本生成"""
        messages = [{"role": "user", "content": prompt}]
        return await self.chat_completion(messages, temperature, max_tokens, **kwargs)

