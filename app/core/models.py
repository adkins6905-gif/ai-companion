"""
数据模型定义 - Data Models
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
import uuid


class MessageRole(str, Enum):
    """消息角色"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class IntentType(str, Enum):
    """意图类型"""
    QUERY = "query"
    TASK = "task"
    CHAT = "chat"
    HELP = "help"
    SHARE = "share"
    FEEDBACK = "feedback"


class EmotionType(str, Enum):
    """情绪类型"""
    # 主要情绪
    JOY = "joy"
    INTEREST = "interest"
    SURPRISE = "surprise"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    DISGUST = "disgust"
    # 复合情绪
    CONCERN = "concern"
    FRUSTRATION = "frustration"
    EXCITEMENT = "excitement"
    LONELINESS = "loneliness"
    OVERWHELM = "overwhelm"
    FATIGUE = "fatigue"


class CommunicationStyle(str, Enum):
    """沟通风格"""
    FORMAL = "formal"
    CASUAL = "casual"
    FRIENDLY = "friendly"
    PROFESSIONAL = "professional"


@dataclass
class Message:
    """聊天消息"""
    role: MessageRole
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)
    
    def __post_init__(self):
        if isinstance(self.role, str):
            self.role = MessageRole(self.role)
    
    def to_dict(self) -> dict:
        return {
            "role": self.role.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }


@dataclass
class Intent:
    """用户意图"""
    type: IntentType
    confidence: float = 1.0
    sub_type: str = ""
    entities: dict = field(default_factory=dict)
    
    def __post_init__(self):
        if isinstance(self.type, str):
            self.type = IntentType(self.type)


@dataclass
class Emotion:
    """情绪分析结果"""
    primary: EmotionType
    intensity: float = 0.5
    secondary: EmotionType = None
    confidence: float = 0.5
    triggers: list = field(default_factory=list)
    suggested_response: str = ""
    
    def __post_init__(self):
        if isinstance(self.primary, str):
            self.primary = EmotionType(self.primary)
        if self.secondary and isinstance(self.secondary, str):
            self.secondary = EmotionType(self.secondary)


@dataclass
class UserProfile:
    """用户画像"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    birthday: str = ""
    location: str = ""
    company: str = ""
    position: str = ""
    bio: str = ""
    interests: list = field(default_factory=list)
    dislikes: list = field(default_factory=list)
    communication_style: CommunicationStyle = CommunicationStyle.FRIENDLY
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "birthday": self.birthday,
            "location": self.location,
            "company": self.company,
            "position": self.position,
            "bio": self.bio,
            "interests": self.interests,
            "dislikes": self.dislikes,
            "communication_style": self.communication_style.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


@dataclass
class WorkingMemory:
    """工作记忆 - 当前会话上下文"""
    session_id: str
    messages: list = field(default_factory=list)
    current_topic: str = ""
    user_intent: Intent = None
    user_emotion: Emotion = None
    context_summary: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: datetime = None
    
    def add_message(self, message: Message):
        """添加消息到工作记忆"""
        self.messages.append(message)
        # 保持最大消息数限制
        max_messages = 20
        if len(self.messages) > max_messages:
            self.messages = self.messages[-max_messages:]
    
    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "messages": [m.to_dict() for m in self.messages],
            "current_topic": self.current_topic,
            "user_intent": self.user_intent.__dict__ if self.user_intent else None,
            "user_emotion": self.user_emotion.__dict__ if self.user_emotion else None,
            "context_summary": self.context_summary,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None
        }


@dataclass
class Episode:
    """情景记忆 - 历史交互"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str = ""
    session_id: str = ""
    messages: list = field(default_factory=list)
    topic: str = ""
    summary: str = ""
    key_points: list = field(default_factory=list)
    emotional_arc: list = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.now)
    end_time: datetime = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "messages": [m.to_dict() for m in self.messages],
            "topic": self.topic,
            "summary": self.summary,
            "key_points": self.key_points,
            "emotional_arc": self.emotional_arc,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None
        }


@dataclass
class KnowledgeItem:
    """知识库条目"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    content: str = ""
    category: str = ""  # personal, work, interest, document
    tags: list = field(default_factory=list)
    importance: float = 0.5
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "content": self.content,
            "category": self.category,
            "tags": self.tags,
            "importance": self.importance,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


@dataclass
class Relationship:
    """关系网络中的人物关系"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    relationship_type: str = ""  # family, friend, colleague
    description: str = ""
    important_dates: list = field(default_factory=list)  # birthday, anniversary
    notes: str = ""
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "relationship_type": self.relationship_type,
            "description": self.description,
            "important_dates": self.important_dates,
            "notes": self.notes
        }


@dataclass
class ChatRequest:
    """聊天请求"""
    message: str
    stream: bool = False
    context: dict = field(default_factory=dict)
    
    def validate(self) -> bool:
        return bool(self.message.strip())


@dataclass
class ChatResponse:
    """聊天响应"""
    response: str
    intents_detected: list = field(default_factory=list)
    emotions_detected: dict = field(default_factory=dict)
    memory_updated: bool = False
    actions_taken: list = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "response": self.response,
            "intents_detected": self.intents_detected,
            "emotions_detected": self.emotions_detected,
            "memory_updated": self.memory_updated,
            "actions_taken": self.actions_taken
        }


@dataclass
class AICompanionConfig:
    """AI Companion 配置"""
    name: str = "AI Companion"
    personality_traits: list = field(default_factory=lambda: [
        "thoughtful", "helpful", "warm", "sometimes_playful"
    ])
    greeting: str = "Hey there! 👋"
    closing: str = "Talk later! take care 😊"
    proactivity_level: str = "balanced"  # low | balanced | high
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "personality_traits": self.personality_traits,
            "greeting": self.greeting,
            "closing": self.closing,
            "proactivity_level": self.proactivity_level
        }