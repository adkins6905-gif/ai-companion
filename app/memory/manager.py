"""
记忆管理器 - Memory Manager
负责工作记忆、情景记忆、语义记忆的存储和检索
"""

import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from collections import defaultdict

from ..core.models import (
    UserProfile, WorkingMemory, Episode, KnowledgeItem,
    Message, MessageRole
)


class MemoryManager:
    """
    记忆管理器
    
    分层管理:
    - Working Memory: 当前会话（内存级别）
    - Episodic Memory: 历史交互（文件系统/数据库）
    - Semantic Memory: 用户画像和知识（持久化）
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.memory_config = config.get("memory", {})
        
        # 在内存中存储工作记忆
        self.working_memories: Dict[str, WorkingMemory] = {}
        
        # 在内存中存储情景记忆（简化版，生产环境应使用数据库）
        self.episodes: List[Episode] = []
        
        # 在内存中存储语义记忆
        self.user_profiles: Dict[str, UserProfile] = {}
        
        # 语义记忆存储
        self.semantic_memories: Dict[str, List[KnowledgeItem]] = defaultdict(list)
        
    async def initialize(self, user_id: str):
        """初始化用户记忆"""
        # 加载用户画像
        profile = self.user_profiles.get(user_id)
        if not profile:
            profile = UserProfile(id=user_id)
            self.user_profiles[user_id] = profile
        
        return profile
    
    # ========== 工作记忆 ==========
    
    def create_working_memory(self, session_id: str) -> WorkingMemory:
        """创建工作记忆"""
        ttl_minutes = self.memory_config.get("working_memory", {}).get("ttl_minutes", 60)
        expires_at = datetime.now() + timedelta(minutes=ttl_minutes)
        
        working_memory = WorkingMemory(
            session_id=session_id,
            expires_at=expires_at
        )
        self.working_memories[session_id] = working_memory
        
        return working_memory
    
    def get_working_memory(self, session_id: str) -> Optional[WorkingMemory]:
        """获取工作记忆"""
        memory = self.working_memories.get(session_id)
        
        # 检查是否过期
        if memory and memory.expires_at and datetime.now() > memory.expires_at:
            del self.working_memories[session_id]
            return None
        
        return memory
    
    def update_working_memory(self, session_id: str, message: Message):
        """更新工作记忆"""
        memory = self.working_memories.get(session_id)
        if memory:
            memory.add_message(message)
    
    # ========== 情景记忆 ==========
    
    async def save_episode(self, episode: Episode):
        """保存情景记忆"""
        # 生成摘要
        if not episode.summary:
            episode.summary = self._generate_episode_summary(episode.messages)
        
        # 提取关键点
        if not episode.key_points:
            episode.key_points = self._extract_key_points(episode.messages)
        
        self.episodes.append(episode)
        
        # 限制存储数量
        max_episodes = self.memory_config.get("episodic_memory", {}).get("retention_days", 30)
        if len(self.episodes) > max_episodes * 10:  # 假设每天最多10个会话
            self.episodes = self.episodes[-max_episodes * 10:]
    
    def _generate_episode_summary(self, messages: List[Message]) -> str:
        """生成会话摘要"""
        if not messages:
            return ""
        
        # 简单实现：取第一条和最后一条消息
        user_msgs = [m for m in messages if m.role == MessageRole.USER]
        if user_msgs:
            first = user_msgs[0].content[:50]
            last = user_msgs[-1].content[:50]
            return f"从 '{first}...' 到 '{last}...'"
        
        return "会话记录"
    
    def _extract_key_points(self, messages: List[Message]) -> List[str]:
        """提取关键点"""
        points = []
        
        for msg in messages:
            if msg.role == MessageRole.USER:
                # 简单提取：长消息可能是重要信息
                if len(msg.content) > 30:
                    points.append(msg.content[:100])
        
        return points[:5]  # 最多5个
    
    async def retrieve_memories(
        self, 
        query: str, 
        limit: int = 3,
        time_range_days: int = 30
    ) -> List[Episode]:
        """检索情景记忆"""
        results = []
        
        # 按时间过滤
        cutoff = datetime.now() - timedelta(days=time_range_days)
        
        for episode in reversed(self.episodes):
            if episode.start_time < cutoff:
                continue
            
            # 简单匹配：查询词在摘要或关键点中
            query_lower = query.lower()
            if (query_lower in episode.summary.lower() or
                any(query_lower in p.lower() for p in episode.key_points)):
                results.append(episode)
            
            if len(results) >= limit:
                break
        
        return results
    
    async def count_episodes(self) -> int:
        """获取情景记忆数量"""
        return len(self.episodes)
    
    # ========== 语义记忆 (用户画像) ==========
    
    async def load_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """加载用户画像"""
        return self.user_profiles.get(user_id)
    
    async def save_user_profile(self, profile: UserProfile):
        """保存用户画像"""
        self.user_profiles[profile.id] = profile
    
    async def update_user_profile(self, user_id: str, data: dict) -> UserProfile:
        """更新用户画像"""
        profile = self.user_profiles.get(user_id)
        
        if not profile:
            profile = UserProfile(id=user_id)
        
        for key, value in data.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        
        profile.updated_at = datetime.now()
        self.user_profiles[user_id] = profile
        
        return profile
    
    # ========== 语义记忆 (知识) ==========
    
    async def add_semantic_memory(
        self, 
        user_id: str, 
        item: KnowledgeItem
    ):
        """添加语义记忆"""
        self.semantic_memories[user_id].append(item)
    
    async def get_semantic_memories(
        self, 
        user_id: str, 
        category: str = None
    ) -> List[KnowledgeItem]:
        """获取语义记忆"""
        memories = self.semantic_memories.get(user_id, [])
        
        if category:
            return [m for m in memories if m.category == category]
        
        return memories
    
    # ========== 统一接口 ==========
    
    async def get_all_memories(self) -> dict:
        """获取所有记忆（调试用）"""
        return {
            "working_memories_count": len(self.working_memories),
            "episodes_count": len(self.episodes),
            "user_profiles_count": len(self.user_profiles),
            "recent_episodes": [
                {
                    "id": e.id,
                    "summary": e.summary,
                    "start_time": e.start_time.isoformat()
                }
                for e in self.episodes[-5:]
            ]
        }
    
    async def clear_old_memories(self, days: int = 30):
        """清理旧记忆"""
        cutoff = datetime.now() - timedelta(days=days)
        
        # 清理过期的工作记忆
        expired = [
            sid for sid, wm in self.working_memories.items()
            if wm.expires_at and wm.expires_at < cutoff
        ]
        for sid in expired:
            del self.working_memories[sid]
        
        # 清理旧的 episodes
        self.episodes = [
            e for e in self.episodes
            if e.start_time > cutoff
        ]