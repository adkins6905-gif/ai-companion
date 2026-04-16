"""
AI Companion 核心类 - Main Companion
整合所有子系统的主入口
"""

import os
import json
import yaml
from datetime import datetime
from typing import Optional, Dict, List, Any
import uuid

from .models import (
    Message, MessageRole, Intent, Emotion, IntentType, EmotionType,
    UserProfile, WorkingMemory, Episode, KnowledgeItem, Relationship,
    ChatRequest, ChatResponse, AICompanionConfig
)
from ..memory.manager import MemoryManager
from ..perception.engine import PerceptionEngine
from ..knowledge.service import KnowledgeService
from ..utils.llm import LLMClient


class AICompanion:
    """
    AI Companion 主类
    
    整合以下子系统:
    - Memory Manager: 多层记忆系统
    - Perception Engine: 感知引擎 (意图识别、情绪识别)
    - Knowledge Service: 知识库服务
    - LLM Client: 大语言模型客户端
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """初始化 AI Companion"""
        # 加载配置
        self.config = self._load_config(config_path)
        
        # 初始化各个子系统
        self.memory_manager = MemoryManager(self.config)
        self.perception_engine = PerceptionEngine(self.config)
        self.knowledge_service = KnowledgeService(self.config)
        self.llm_client = LLMClient(self.config)
        
        # 用户数据和状态
        self.user_profile: Optional[UserProfile] = None
        self.current_session: Optional[WorkingMemory] = None
        self.ai_config = AICompanionConfig()
        
        # 会话管理
        self.sessions: Dict[str, WorkingMemory] = {}
        
    def _load_config(self, config_path: Optional[str] = None) -> dict:
        """加载配置文件"""
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(__file__), 
                "..", "..", "config.yaml"
            )
        
        # 尝试环境变量替换
        config_str = open(config_path).read()
        for key, value in os.environ.items():
            config_str = config_str.replace(f"${{{key}}}", value)
        
        return yaml.safe_load(config_str)
    
    async def initialize(self, user_id: str = "default"):
        """初始化用户会话"""
        # 加载用户画像
        self.user_profile = await self.memory_manager.load_user_profile(user_id)
        if not self.user_profile:
            self.user_profile = UserProfile(id=user_id)
            await self.memory_manager.save_user_profile(self.user_profile)
        
        # 创建新会话
        session_id = str(uuid.uuid4())
        self.current_session = WorkingMemory(session_id=session_id)
        self.sessions[session_id] = self.current_session
        
        return {
            "message": self.ai_config.greeting,
            "session_id": session_id,
            "user_profile": self.user_profile.to_dict()
        }
    
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        处理聊天消息 - 主入口方法
        
        流程:
        1. 感知层: 识别意图和情绪
        2. 记忆层: 获取相关记忆和上下文
        3. 知识层: 检索相关知识
        4. LLM层: 生成回复
        5. 行动层: 执行主动服务
        6. 记忆层: 更新记忆
        """
        # 1. 创建用户消息
        user_message = Message(
            role=MessageRole.USER,
            content=request.message
        )
        
        # 将消息添加到当前会话
        if self.current_session:
            self.current_session.add_message(user_message)
        
        # 2. 意图识别
        intent = await self.perception_engine.detect_intent(
            request.message,
            self.current_session.messages if self.current_session else []
        )
        
        # 3. 情绪识别
        emotion = await self.perception_engine.detect_emotion(
            request.message,
            self.current_session.messages if self.current_session else []
        )
        
        # 更新工作记忆中的意图和情绪
        if self.current_session:
            self.current_session.user_intent = intent
            self.current_session.user_emotion = emotion
        
        # 4. 知识检索
        relevant_knowledge = await self.knowledge_service.search(
            request.message,
            limit=5
        )
        
        # 5. 历史记忆检索
        relevant_memories = await self.memory_manager.retrieve_memories(
            request.message,
            limit=3
        )
        
        # 6. 构建提示词
        prompt = self._build_prompt(
            user_message=user_message,
            intent=intent,
            emotion=emotion,
            knowledge=relevant_knowledge,
            memories=relevant_memories,
            context=request.context
        )
        
        # 7. 调用 LLM 生成回复
        llm_response = await self.llm_client.generate(prompt)
        
        # 8. 创建助手消息
        assistant_message = Message(
            role=MessageRole.ASSISTANT,
            content=llm_response
        )
        
        # 更新工作记忆
        if self.current_session:
            self.current_session.add_message(assistant_message)
        
        # 9. 提取并存储新知识
        await self._extract_and_store_knowledge(
            user_message=user_message,
            assistant_message=assistant_message,
            intent=intent,
            emotion=emotion
        )
        
        # 10. 检查主动服务触发
        proactive_actions = await self._check_proactive_triggers(
            intent, emotion, request.context
        )
        
        # 如果有主动服务，追加到回复
        if proactive_actions:
            llm_response += "\n\n" + proactive_actions
        
        # 11. 生成响应
        response = ChatResponse(
            response=llm_response,
            intents_detected=[intent.type.value] if intent else [],
            emotions_detected={
                "primary": emotion.primary.value if emotion else None,
                "intensity": emotion.intensity if emotion else 0
            },
            memory_updated=True,
            actions_taken=["logged_interaction"]
        )
        
        return response
    
    def _build_prompt(
        self,
        user_message: Message,
        intent: Intent,
        emotion: Emotion,
        knowledge: List[KnowledgeItem],
        memories: List[Episode],
        context: dict
    ) -> str:
        """构建提示词"""
        # 系统提示词
        system_prompt = f"""你是一个有个性的AI助手，名叫{self.ai_config.name}。
你的性格特点是: {', '.join(self.ai_config.personality_traits)}
你喜欢用温暖、亲切的方式与用户交流。

用户信息:
- 名字: {self.user_profile.name if self.user_profile else '用户'}
- 兴趣: {', '.join(self.user_profile.interests) if self.user_profile and self.user_profile.interests else '未知'}
- 沟通风格: {self.user_profile.communication_style.value if self.user_profile else 'friendly'}
"""
        
        # 添加相关知识
        if knowledge:
            system_prompt += "\n\n相关知识:"
            for k in knowledge[:3]:
                system_prompt += f"\n- {k.content}"
        
        # 添加相关记忆
        if memories:
            system_prompt += "\n\n历史交互:"
            for m in memories[:2]:
                system_prompt += f"\n- {m.summary}"
        
        # 添加当前上下文
        if context:
            system_prompt += f"\n\n当前场景: {context}"
        
        # 检测到的意图和情绪
        if intent:
            system_prompt += f"\n\n检测到用户意图: {intent.type.value}"
        if emotion:
            system_prompt += f"\n检测到用户情绪: {emotion.primary.value} (强度: {emotion.intensity})"
        
        # 用户消息
        user_prompt = f"\n\n用户说: {user_message.content}"
        
        # 总结
        full_prompt = system_prompt + user_prompt
        
        return full_prompt
    
    async def _extract_and_store_knowledge(
        self,
        user_message: Message,
        assistant_message: Message,
        intent: Intent,
        emotion: Emotion
    ):
        """从对话中提取并存储新知识"""
        # 使用 LLM 提取实体和信息
        extraction_prompt = f"""从以下对话中提取结构化信息，返回JSON格式:
用户消息: {user_message.content}
助手回复: {assistant_message.content}

需要提取的信息:
1. 用户提到的姓名、生日、日期
2. 用户提到的工作相关信息
3. 用户提到的兴趣爱好
4. 用户提到的重要人物或关系
5. 用户表达的好恶

如果没有任何有用信息，返回空JSON: {{}}
"""
        
        try:
            result = await self.llm_client.generate(extraction_prompt)
            data = json.loads(result)
            
            if data:
                # 存储提取的信息
                for key, value in data.items():
                    if value:
                        item = KnowledgeItem(
                            content=str(value),
                            category=key,
                            importance=0.6
                        )
                        await self.knowledge_service.add(item)
        except:
            pass
    
    async def _check_proactive_triggers(
        self,
        intent: Intent,
        emotion: Emotion,
        context: dict
    ) -> str:
        """检查并执行主动服务触发"""
        actions = []
        
        # 检查情绪 - 如果用户情绪不好，主动关心
        if emotion and emotion.primary in [
            EmotionType.SADNESS,
            EmotionType.FATIGUE,
            EmotionType.LONELINESS
        ] and emotion.intensity > 0.6:
            关怀_messages = {
                EmotionType.SADNESS: "我建议你休息一下，放松心情。有什么想聊的，我可以陪你说说话 😊",
                EmotionType.FATIGUE: "工作辛苦了！记得适当休息，喝杯水放松一下吧 💪",
                EmotionType.LONELINESS: "我在这里陪你聊聊吧 😊 最近怎么样？"
            }
            actions.append(关怀_messages[emotion.primary])
        
        # 检查重要日期 - 提前提醒
        important_dates = await self.knowledge_service.get_important_dates()
        today = datetime.now().strftime("%Y-%m-%d")
        for date in important_dates:
            if date.startswith(today[:7]):  # 同月
                actions.append(f"提醒: 今天是重要日期，记得关注哦！")
        
        return "\n\n".join(actions) if actions else ""
    
    async def get_memory(self) -> dict:
        """获取用户记忆"""
        return await self.memory_manager.get_all_memories()
    
    async def update_profile(self, profile_data: dict) -> UserProfile:
        """更新用户画像"""
        if self.user_profile:
            for key, value in profile_data.items():
                if hasattr(self.user_profile, key):
                    setattr(self.user_profile, key, value)
            self.user_profile.updated_at = datetime.now()
            await self.memory_manager.save_user_profile(self.user_profile)
        
        return self.user_profile
    
    async def add_knowledge(self, content: str, category: str = "personal", tags: list = None) -> KnowledgeItem:
        """手动添加知识"""
        item = KnowledgeItem(
            content=content,
            category=category,
            tags=tags or []
        )
        return await self.knowledge_service.add(item)
    
    async def search_knowledge(self, query: str) -> List[KnowledgeItem]:
        """搜索知识库"""
        return await self.knowledge_service.search(query)
    
    def get_session_id(self) -> str:
        """获取当前会话 ID"""
        return self.current_session.session_id if self.current_session else None
    
    async def end_session(self):
        """结束当前会话并归档"""
        if self.current_session:
            # 将会话归档到情景记忆
            episode = Episode(
                session_id=self.current_session.session_id,
                messages=self.current_session.messages,
                topic=self.current_session.current_topic,
                end_time=datetime.now()
            )
            await self.memory_manager.save_episode(episode)
            
            # 清理工作记忆
            session_id = self.current_session.session_id
            if session_id in self.sessions:
                del self.sessions[session_id]
            
            self.current_session = None
    
    async def get_stats(self) -> dict:
        """获取系统统计信息"""
        stats = {
            "sessions_count": len(self.sessions),
            "knowledge_count": await self.knowledge_service.count(),
            "episodes_count": await self.memory_manager.count_episodes()
        }
        
        if self.user_profile:
            stats["user_name"] = self.user_profile.name
            stats["user_interests"] = self.user_profile.interests
        
        return stats