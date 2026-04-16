"""
知识服务 - Knowledge Service
负责知识库的存储、检索和管理
"""

import json
from datetime import datetime
from typing import List, Optional
from collections import defaultdict

from ..core.models import KnowledgeItem


class KnowledgeService:
    """
    知识库服务
    
    管理:
    - 向量存储 (语义搜索)
    - 结构化存储 (分类查询)
    - 关系图谱 (知识关联)
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.knowledge_config = config.get("knowledge", {})
        
        # 在内存中存储（简化版，生产环境应使用向量数据库）
        self.knowledge_items: List[KnowledgeItem] = []
        
        # 按类别索引
        self.category_index: dict[str, List[KnowledgeItem]] = defaultdict(list)
        
        # 重要日期索引
        self.important_dates: List[str] = []
        
    async def add(self, item: KnowledgeItem) -> KnowledgeItem:
        """添加知识条目"""
        self.knowledge_items.append(item)
        
        # 更新索引
        self.category_index[item.category].append(item)
        
        # 检查是否是重要日期
        if item.category == "important_date":
            self.important_dates.append(item.content)
        
        return item
    
    async def search(
        self, 
        query: str, 
        category: str = None,
        limit: int = 5
    ) -> List[KnowledgeItem]:
        """语义搜索知识"""
        results = []
        query_lower = query.lower()
        
        # 遍历所有知识项
        for item in reversed(self.knowledge_items):
            # 类别过滤
            if category and item.category != category:
                continue
            
            # 简单匹配：查询词在内容或标签中
            if (query_lower in item.content.lower() or
                any(query_lower in tag.lower() for tag in item.tags)):
                results.append(item)
            
            if len(results) >= limit:
                break
        
        # 如果没有精确匹配，进行模糊匹配
        if not results:
            # 返回最近的任意知识
            results = self.knowledge_items[-limit:]
        
        return results
    
    async def get_by_category(self, category: str) -> List[KnowledgeItem]:
        """按类别获取知识"""
        return self.category_index.get(category, [])
    
    async def get_important_dates(self) -> List[str]:
        """获取重要日期"""
        return self.important_dates
    
    async def count(self) -> int:
        """获取知识条目数量"""
        return len(self.knowledge_items)
    
    async def update(self, item_id: str, data: dict) -> Optional[KnowledgeItem]:
        """更新知识条目"""
        for item in self.knowledge_items:
            if item.id == item_id:
                for key, value in data.items():
                    if hasattr(item, key):
                        setattr(item, key, value)
                item.updated_at = datetime.now()
                return item
        
        return None
    
    async def delete(self, item_id: str) -> bool:
        """删除知识条目"""
        for i, item in enumerate(self.knowledge_items):
            if item.id == item_id:
                # 从类别索引中移除
                self.category_index[item.category].remove(item)
                # 从列表中移除
                self.knowledge_items.pop(i)
                return True
        
        return False
    
    async def get_all(self) -> List[KnowledgeItem]:
        """获取所有知识"""
        return self.knowledge_items
    
    def add_relationship(self, item1_id: str, item2_id: str, relation: str):
        """添加知识关联（简化版）"""
        # 在实际实现中，这里会使用图数据库
        pass
    
    def get_related(self, item_id: str) -> List[KnowledgeItem]:
        """获取相关知识（简化版）"""
        return []
    
    async def clear(self):
        """清空知识库"""
        self.knowledge_items.clear()
        self.category_index.clear()
        self.important_dates.clear()