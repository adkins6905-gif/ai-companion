"""
LLM 客户端 - LLM Client
负责与大语言模型 API 交互
"""

import os
import json
from typing import Optional, List, Dict, Any

# 尝试导入 OpenAI（可选）
try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


class LLMClient:
    """
    LLM 客户端
    
    支持:
    - OpenAI API (GPT-4, GPT-3.5)
    - Anthropic API (Claude)
    - 本地模型
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.llm_config = config.get("llm", {})
        
        self.provider = self.llm_config.get("provider", "openai")
        self.model = self.llm_config.get("model", "gpt-4")
        self.temperature = self.llm_config.get("temperature", 0.7)
        self.max_tokens = self.llm_config.get("max_tokens", 2000)
        
        # 初始化客户端
        self.client = None
        self._init_client()
        
    def _init_client(self):
        """初始化 LLM 客户端"""
        if self.provider == "openai" and OPENAI_AVAILABLE:
            api_key = os.environ.get("OPENAI_API_KEY", "")
            if api_key:
                self.client = AsyncOpenAI(api_key=api_key)
        
        # 如果没有 OpenAI，使用模拟响应
        if not self.client:
            print("⚠️  Warning: No LLM client available, using mock responses")
    
    async def generate(
        self, 
        prompt: str,
        system_prompt: str = None,
        **kwargs
    ) -> str:
        """
        生成文本
        
        参数:
            prompt: 用户提示词
            system_prompt: 系统提示词（可选）
        
        返回:
            生成的文本
        """
        if self.client:
            return await self._generate_openai(prompt, system_prompt, **kwargs)
        else:
            return self._generate_mock(prompt, system_prompt)
    
    async def _generate_openai(
        self, 
        prompt: str,
        system_prompt: str = None,
        **kwargs
    ) -> str:
        """使用 OpenAI API 生成"""
        messages = []
        
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        messages.append({
            "role": "user", 
            "content": prompt
        })
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=kwargs.get("temperature", self.temperature),
                max_tokens=kwargs.get("max_tokens", self.max_tokens)
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"LLM Error: {e}")
            return self._generate_mock(prompt, system_prompt)
    
    def _generate_mock(self, prompt: str, system_prompt: str = None) -> str:
        """
        生成模拟响应（当没有可用 LLM 时）
        
        根据提示词中的关键词生成合适的回应
        """
        prompt_lower = prompt.lower()
        
        # 检测情绪并生成相应回应
        if "累" in prompt_lower or "疲劳" in prompt_lower:
            return "听起来你今天很辛苦呢 💪 工作再忙也要注意休息啊！有什么我能帮你的吗？"
        
        if "开心" in prompt_lower or "高兴" in prompt_lower:
            return "太棒了！听到你开心我也开心 😊 有什么好事吗？"
        
        if "难过" in prompt_lower or "伤心" in prompt_lower:
            return "我在这里陪你聊聊吧 😊 有什么心事想说说吗？"
        
        if "生气" in prompt_lower or "愤怒" in prompt_lower:
            return "消消气消消气 😤 先冷静一下，跟我说说发生了什么事？"
        
        if "害怕" in prompt_lower or "担心" in prompt_lower:
            return "别担心，有我在呢 😊 告诉我你在担心什么？"
        
        if "帮助" in prompt_lower or "帮忙" in prompt_lower:
            return "当然可以帮你的！告诉我具体需要什么帮助？"
        
        if "怎么" in prompt_lower or "如何" in prompt_lower or "？" in prompt_lower:
            return "好问题！让我想想... 根据你的情况，我建议你可以"
        
        # 默认友好回复
        default_responses = [
            "明白了！还有什么想聊的吗？😊",
            "我听着呢，继续说吧~",
            "嗯嗯，我理解你想表达的。还有什么呢？",
            "好的！有什么我可以帮你的吗？",
            "收到！让我们继续聊聊吧 😊"
        ]
        
        return default_responses[hash(prompt) % len(default_responses)]
    
    async def get_embedding(self, text: str) -> List[float]:
        """获取文本的 embedding 向量"""
        if self.client:
            try:
                response = await self.client.embeddings.create(
                    model="text-embedding-ada-002",
                    input=text
                )
                return response.data[0].embedding
            except:
                pass
        
        # 返回随机向量（模拟）
        import random
        return [random.random() for _ in range(1536)]
    
    async def generate_json(
        self, 
        prompt: str,
        schema: dict = None
    ) -> dict:
        """生成 JSON 格式输出"""
        response = await self.generate(prompt)
        
        try:
            # 尝试解析为 JSON
            return json.loads(response)
        except:
            # 返回默认结构
            return {}
    
    async def list_models(self) -> List[str]:
        """列出可用模型"""
        if self.provider == "openai":
            return ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"]
        elif self.provider == "anthropic":
            return ["claude-3-opus", "claude-3-sonnet", "claude-3-haiku"]
        
        return ["mock-model"]
    
    def get_config(self) -> dict:
        """获取当前配置"""
        return {
            "provider": self.provider,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }