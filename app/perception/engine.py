"""
感知引擎 - Perception Engine
意图识别、情绪识别、上下文分析
"""

import re
from typing import List, Optional
from dataclasses import dataclass

from ..core.models import (
    Message, Intent, IntentType, Emotion, EmotionType
)


@dataclass
class IntentPattern:
    """意图匹配模式"""
    intent_type: IntentType
    patterns: List[str]
    keywords: List[str]


@dataclass  
class EmotionPattern:
    """情绪匹配模式"""
    emotion_type: EmotionType
    patterns: List[str]
    keywords: List[str]
    emoji: List[str]


class PerceptionEngine:
    """
    感知引擎
    
    功能:
    - 意图识别: 识别用户想做什么
    - 情绪识别: 识别用户情绪状态
    - 上下文分析: 理解对话上下文
    """
    
    def __init__(self, config: dict):
        self.config = config
        self.perception_config = config.get("perception", {})
        
        # 意图模式
        self.intent_patterns = self._init_intent_patterns()
        
        # 情绪模式
        self.emotion_patterns = self._init_emotion_patterns()
    
    def _init_intent_patterns(self) -> List[IntentPattern]:
        """初始化意图模式"""
        return [
            IntentPattern(
                intent_type=IntentType.QUERY,
                patterns=[r"什么是", r"怎么", r"如何", r"为什么", r"在哪"],
                keywords=["什么", "怎么", "如何", "为什么", "哪", "?", "请问"]
            ),
            IntentPattern(
                intent_type=IntentType.TASK,
                patterns=[r"帮我做", r"帮我", r"请帮我", r"能不能帮我"],
                keywords=["做", "帮我", "请帮我", "能不能", "帮我做", "安排"]
            ),
            IntentPattern(
                intent_type=IntentType.CHAT,
                patterns=[r"今天怎么样", r"最近好", r"闲聊"],
                keywords=["你好", "哈喽", "嘿", "干嘛", "聊天", "闲聊"]
            ),
            IntentPattern(
                intent_type=IntentType.HELP,
                patterns=[r"帮帮我", r"救命", r"救命啊"],
                keywords=["帮帮我", "救命", "求助", "帮忙", "helper"]
            ),
            IntentPattern(
                intent_type=IntentType.SHARE,
                patterns=[r"告诉你", r"我刚", r"我发现"],
                keywords=["告诉你", "我刚", "我发现", "跟你说", "分享"]
            ),
            IntentPattern(
                intent_type=IntentType.FEEDBACK,
                patterns=[r"很好", r"不好", r"建议"],
                keywords=["很好", "不错", "不好", "太差", "建议", "反馈"]
            )
        ]
    
    def _init_emotion_patterns(self) -> List[EmotionPattern]:
        """初始化情绪模式"""
        return [
            EmotionPattern(
                emotion_type=EmotionType.JOY,
                patterns=["开心", "高兴", "快乐"],
                keywords=["开心", "高兴", "快乐", "太棒了", "awesome", "好开心"],
                emoji=["😊", "😄", "🎉", "🥳"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.SADNESS,
                patterns=["难过", "伤心", "沮丧"],
                keywords=["难过", "伤心", "沮丧", "郁闷", "不开心", "sad"],
                emoji=["😢", "😞", "😔"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.ANGER,
                patterns=["生气", "愤怒", "不爽"],
                keywords=["生气", "愤怒", "不爽", "气愤", "fuck", "damn"],
                emoji=["😠", "😡", "🤬"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.FEAR,
                patterns=["害怕", "担心", "恐惧"],
                keywords=["害怕", "担心", "恐惧", "焦虑", "担心"],
                emoji=["😨", "😰", "焦虑"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.FATIGUE,
                patterns=["累", "困", "疲惫", "疲倦"],
                keywords=["累", "困", "疲惫", "疲倦", "好累", "困死了", "好困"],
                emoji=["😴", "😪", "🥱"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.LONELINESS,
                patterns=["孤独", "寂寞", "一个人"],
                keywords=["孤独", "寂寞", "一个人", "没人", "孤单"],
                emoji=["😔", "🥺"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.CONCERN,
                patterns=["担心", "忧虑"],
                keywords=["担心", "忧虑", "怕", "不安"],
                emoji=["😟", "😳"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.FRUSTRATION,
                patterns=["挫折", "失败", "搞不定"],
                keywords=["搞不定", "失败", "不行", "做不到", "挫折", "受挫"],
                emoji=["😤", "😣"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.EXCITEMENT,
                patterns=["兴奋", "激动"],
                keywords=["兴奋", "激动", "超激动", "好兴奋"],
                emoji=["🤩", "🎊"]
            ),
            EmotionPattern(
                emotion_type=EmotionType.OVERWHELM,
                patterns=["太多", "忙不过来", "压力"],
                keywords=["忙", "太多", "忙不过来", "压力", "亚历山大"],
                emoji=["😵", "🤯"]
            )
        ]
    
    async def detect_intent(
        self, 
        message: str, 
        history: List[Message] = None
    ) -> Intent:
        """识别用户意图"""
        message_lower = message.lower()
        
        best_intent = Intent(
            type=IntentType.CHAT,  # 默认闲聊
            confidence=0.5
        )
        
        # 遍历所有意图模式
        for pattern in self.intent_patterns:
            # 关键词匹配（优先）
            for kw in pattern.keywords:
                if kw in message_lower:
                    best_intent = Intent(
                        type=pattern.intent_type,
                        confidence=0.7
                    )
                    break
            
            if best_intent.confidence >= 0.7:
                break
        
        # 考虑历史上下文
        if history and len(history) > 0:
            # 如果之前已经在讨论某个话题，保持话题
            if best_intent.type == IntentType.CHAT:
                # 检查是否是追问
                if message_lower.startswith("为什么") or message_lower.startswith("然后") or "?" in message:
                    best_intent.type = IntentType.QUERY
                    best_intent.confidence = 0.7
        
        return best_intent
    
    async def detect_emotion(
        self, 
        message: str, 
        history: List[Message] = None
    ) -> Emotion:
        """识别用户情绪"""
        message_lower = message.lower()
        
        best_emotion = Emotion(
            primary=EmotionType.INTEREST,  # 默认中性兴趣
            intensity=0.3,
            confidence=0.5
        )
        
        # 检测 emoji
        emoji_score = {}
        for pattern in self.emotion_patterns:
            for emoji in pattern.emoji:
                if emoji in message:
                    emoji_score[pattern.emotion_type] = emoji_score.get(pattern.emotion_type, 0) + 1
        
        # 遍历所有情绪模式 - 关键词匹配
        for pattern in self.emotion_patterns:
            for kw in pattern.keywords:
                if kw in message_lower:
                    intensity = 0.6
                    if "很" in message_lower or "超" in message_lower:
                        intensity = 0.9
                    if "有点" in message_lower or "稍微" in message_lower:
                        intensity = 0.4
                    
                    best_emotion = Emotion(
                        primary=pattern.emotion_type,
                        intensity=intensity,
                        confidence=0.7,
                        triggers=[kw]
                    )
                    break
            
            if best_emotion.confidence >= 0.7:
                break
        
        # 考虑历史上下文
        if history and len(history) > 2:
            # 连续负面情绪累积
            negative_emotions = [
                EmotionType.SADNESS, 
                EmotionType.FATIGUE,
                EmotionType.LONELINESS
            ]
            if best_emotion.primary in negative_emotions:
                best_emotion.intensity = min(1.0, best_emotion.intensity + 0.1)
        
        # 设置建议的响应策略
        best_emotion.suggested_response = self._get_response_strategy(best_emotion)
        
        return best_emotion
    
    def _get_response_strategy(self, emotion: Emotion) -> str:
        """获取响应策略"""
        strategies = {
            EmotionType.JOY: "enthusiastic_acknowledgment",
            EmotionType.SADNESS: "empathetic_support",
            EmotionType.ANGER: "calm_acknowledgment",
            EmotionType.FEAR: "reassurance",
            EmotionType.FATIGUE: "sympathy_and_care",
            EmotionType.LONELINESS: "connection_offer",
            EmotionType.CONCERN: "problem_solving",
            EmotionType.FRUSTRATION: "encouragement",
            EmotionType.EXCITEMENT: "share_excitement",
            EmotionType.OVERWHELM: "prioritization"
        }
        
        return strategies.get(emotion.primary, "neutral")
    
    def analyze_context(self, messages: List[Message]) -> dict:
        """分析对话上下文"""
        if not messages:
            return {
                "topic": "",
                "duration": 0,
                "message_count": 0,
                "sentiment_trend": "neutral"
            }
        
        # 简单实现：统计话题
        topics = []
        for msg in messages:
            if msg.metadata.get("topic"):
                topics.append(msg.metadata.get("topic"))
        
        # 统计情绪趋势
        emotions = []
        for msg in messages:
            if msg.metadata.get("emotion"):
                emotions.append(msg.metadata.get("emotion"))
        
        sentiment_trend = "neutral"
        if emotions:
            positive = sum(1 for e in emotions if e in [EmotionType.JOY, EmotionType.EXCITEMENT])
            negative = sum(1 for e in emotions if e in [
                EmotionType.SADNESS, EmotionType.ANGER, EmotionType.FEAR
            ])
            
            if positive > negative:
                sentiment_trend = "positive"
            elif negative > positive:
                sentiment_trend = "negative"
        
        return {
            "topic": topics[-1] if topics else "",
            "duration": len(messages),
            "message_count": len(messages),
            "sentiment_trend": sentiment_trend
        }