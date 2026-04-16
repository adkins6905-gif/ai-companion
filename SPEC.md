# AI Companion 智能助手系统 - 详细技术规格说明书

> 版本: 1.0 | 日期: 2026-04-16

---

## 📋 目录

1. [系统总览](#系统总览)
2. [记忆系统设计](#记忆系统设计)
3. [知识库架构](#知识库架构)
4. [感知引擎设计](#感知引擎设计)
5. [技术架构](#技术架构)
6. [API 设计](#api-设计)
7. [数据模型](#数据模型)

---

## 1. 系统总览

### 1.1 系统定义

**AI Companion** - 一个具有复杂记忆系统的个性化 AI 助手，能够：
- 连接专属知识库存储用户的私人信息和工作信息
- 通过持续交流感知用户需求并主动提供服务
- 记住用户偏好、习惯、重要关系，形成长期记忆
- 主动关心用户提供帮助和情感支持

### 1.2 核心能力矩阵

| 能力 | 描述 | 优先级 |
|------|------|--------|
| 多轮对话 | 理解上下文的多轮交互能力 | P0 |
| 记忆存储 | 长期存储和检索用户信息 | P0 |
| 知识检索 | 基于语义的知识库查询 | P0 |
| 主动服务 | 主动识别需求并提供帮助 | P1 |
| 情感理解 | 识别用户情绪并适当回应 | P1 |
| 持续学习 | 从交互中学习和适应 | P2 |

### 1.3 系统架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户交互层                               │
│         Web API / WebSocket / CLI / 语音接口                    │
└─────────────────────────────┬───────────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────────┐
│                        核心服务层                                 │
│  ┌───────────────┐ ┌───────────────┐ ┌───────────────┐            │
│  │ 对话管理器   │ │ 记忆管理器   │ │ 感知引擎     │            │
│  │ Conversation │ │ Memory       │ │ Perception   │            │
│  │ Manager      │ │ Manager      │ │ Engine       │            │
│  └───────────────┘ └───────────────┘ └───────────────┘            │
│  ┌───────────────┐ ┌───────────────┐ ┌───────────────┐            │
│  │ 知识检索器   │ │ 主动服务引擎│ │ 反思引擎     │            │
│  │ Knowledge    │ │ Proactive    │ │ Reflection   │            │
│  │ Retriever    │ │ Service      │ │ Engine       │            │
│  └───────────────┘ └───────────────┘ └───────────────┘            │
└─────────────────────────────┬───────────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────────┐
│                        数据存储层                                 │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐   │
│  │ 向量数据库│ │ 图数据库  │ │ 传统数据库│ │ 消息队列 │   │
│  │ (语义)    │ │ (关系)    │ │ (结构化)  │ │ (实时)   │   │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. 记忆系统设计

### 2.1 多层记忆架构

记忆系统采用 **Hippocampal-Cortical Theory** 启发的多层架构，模拟人类记忆的工作方式。

```
┌────────────────────────────────────────────────────────────────────┐
│                    记忆层级金字塔                    │
├────────────────────────────────────────────────────────────────────┤
│                                                            │
│                    ┌──────────────┐                          │
│     程序性记忆      │  AI 性格    │ ◄── 相对稳定 / 手动更新   │
│     (Procedural)  │  技能配置   │                          │
│                    └──────────────┘                          │
│                         ▲                                   │
│                    ┌──────────────┐                          │
│     语义记忆       │  用户画像   │ ◄── 长期 / 缓慢变化   │
│     (Semantic)    │  知识网络   │                          │
│                    └──────────────┘                          │
│                         ▲                                   │
│                    ┌──────────────┐                          │
│     情景记忆       │  历史交互   │ ◄── 中期 / 定期压缩   │
│     (Episodic)    │  重要事件   │                          │
│                    └──────────────┘                          │
│                         ▲                                   │
│                    ┌──────────────┐                          │
│     工作记忆       │  当前上下文 │ ◄── 短期 / 会话级    │
│     (Working)     │  即时信息   │                          │
│                    └──────────────┘                          │
│                                                            │
└────────────────────────────────────────────────────────────────────┘
```

### 2.2 各层记忆详细设计

#### 2.2.1 工作记忆 (Working Memory)

**目的**: 存储当前会话的上下文信息

| 字段 | 类型 | 描述 |
|------|------|------|
| session_id | string | 会话唯一标识 |
| messages | list[Message] | 当前会话的消息列表 |
| current_topic | string | 当前讨论的话题 |
| user_intent | Intent | 当前识别的用户意图 |
| user_emotion | Emotion | 当前识别的用户情绪 |
| pending_tasks | list[Task] | 待处理的子任务 |
| context_summary | string | 当前上下文的摘要 |
| created_at | timestamp | 创建时间 |
| expires_at | timestamp | 过期时间 |

**生命周期**: 
- 在会话期间持续更新
- 会话结束后自动过期或归档到情景记忆

**容量限制**: 
- 默认保留最近 20 轮对话
- 超过限制时压缩早期消息

#### 2.2.2 情景记忆 (Episodic Memory)

**目的**: 存储用户与 AI 的历史交互"经历"

| 字段 | 类型 | 描述 |
|------|------|------|
| episode_id | string | 交互事件唯一标识 |
| session_id | string | 原始会话 ID |
| start_time | timestamp | 交互开始时间 |
| end_time | timestamp | 交互结束时间 |
| messages | list[Message] | 完整对话消息 |
| topic | string | 讨论话题 |
| summary | string | 交互摘要 (AI 生成) |
| key_points | list[string] | 关键要点 |
| user_satisfaction | float | 用户满意度评分 |
| emotional_arc | list[Emotion] | 情绪变化曲线 |
| embedding | vector | 向量表示 (用于语义检索) |

**存储策略**:
- 原始消息保留 30 天
- 摘要和关键点永久保留
- 超过 30 天自动压缩为向量 + 摘要

**检索方式**:
- 按时间范围查询
- 按话题聚类检索
- 语义相似度检索 (向量搜索)

#### 2.2.3 语义记忆 (Semantic Memory)

**目的**: 存储结构化的用户知识和关系网络

```
用户画像 (User Profile)
├── 基本信息
│   ├── name: string
│   ├── birthday: date
│   ├── location: string
│   └── contact: dict
│
├── 工作信息
│   ├── company: string
│   ├── position: string
│   ├── projects: list[Project]
│   └── skills: list[string]
│
├── 偏好 (Preferences)
│   ├── communication_style: enum
│   ├── notification_preference: dict
│   ├── interests: list[string]
│   └── dislikes: list[string]
│
├── 习惯 (Habits)
│   ├── working_hours: dict
│   ├── meeting_patterns: list
│   └── productivity_patterns: dict
│
└── 关系网络 (Relationship Graph)
    ├── family: list[Person]
    ├── friends: list[Person]
    └── colleagues: list[Person]
```

**知识图谱结构** (Neo4j)

```cypher
// 实体节点
(user:User {id: "user_001"})
(person:Person {name, relationship})
(project:Project {name, role, status})
(skill:Skill {name, level})
(event:Event {name, date, importance})

// 关系
(user)-[:KNOWS]->(person)
(user)-[:WORKS_ON]->(project)
(user)-[:HAS_SKILL]->(skill)
(user)-[:INTERESTED_IN]->(topic)
(person)-[:RELATED_TO]->(person)
```

#### 2.2.4 程序性记忆 (Procedural Memory)

**目的**: 存储 AI 本身的"性格"和行为模式

| 字段 | 类型 | 默认值 |
|------|------|--------|
| name | string | "AI Companion" |
| personality | dict | 详见下方性格定义 |
| communication_style | enum | friendly |
| response_tone | enum | warm |
| proactivity_level | enum | balanced |
| emotional_range | list[Emotion] | [joy, interest, surprise, sadness, concern, reassurance] |
| skills | list[string] | [conversation, remember, help, comfort] |
| trigger_phrases | dict | 主动服务触发短语 |
| response_templates | dict | 常用回应模板 |

**AI 性格定义** (JSON Schema)

```json
{
  "personality": {
    "core_traits": [
      "thoughtful",
      "helpful",
      "warm",
      "sometimes_playful"
    ],
    "boundaries": {
      "respect_privacy": true,
      "dont_press_for_sensitive_info": true,
      "decline_inappropriate_requests": true
    },
    "communication": {
      "greeting": "Hey there! 👋",
      "closing": "Talk later! take care 😊",
      "error_message": "Oops, something hiccuped. Let me try again!"
    }
  }
}
```

---

## 3. 知识库架构

### 3.1 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                      知识库访问层                         │
│              (统一接口: KnowledgeService)                  │
└─────────────────────────────┬───────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
┌───────▼───────┐    ┌───────▼───────┐    ┌───────▼───────┐
│  向量数据库   │    │  图数据库    │    │  传统数据库  │
│  (Semantic)   │    │  (Semantic)   │    │  (Relational) │
├───────────────┤    ├───────────────┤    ├───────────────┤
│ Pinecone/    │    │ Neo4j/       │    │ PostgreSQL/  │
│ Milvus/      │    │ TuGraph     │    │ SQLite      │
│ Qdrant       │    │             │    │             │
└───────────────┘    └───────────────┘    └───────────────┘
        │                     │                     │
        │            语义检索/          结构化存储/
        │            关系查询            事务处理
        └─────────────────────┼─────────────────────┘
                            │
                    ┌───────▼───────┐
                    │   知识融合层  │
                    │ (Rank &      │
                    │  Re-rank)    │
                    └─────────────┘
```

### 3.2 知识分类

| 类别 | 示例 | 存储方式 | 检索方式 |
|------|------|----------|----------|
| **个人信息** | 姓名、生日、地址 | 关系数据库 | 主键查询 |
| **工作信息** | 公司、职位、项目 | 图数据库 | 关系查询 |
| **偏好信息** | 爱好、不喜欢 | 向量+关系 | 语义搜索 |
| **交互历史** | 之前聊过什么 | 向量存储 | 语义检索 |
| **文档资料** | 笔记、文档 | 向量存储 | 语义检索 |
| **关系网络** | 家人、朋友 | 图数据库 | 路径查询 |

### 3.3 索引策略

#### 向量索引

```python
# 向量库集合配置
collections = {
    "user_conversations": {
        "dimension": 1536,  # OpenAI embedding dimension
        "metric": "cosine",
        "metadata": ["session_id", "timestamp", "topic"]
    },
    "user_knowledge": {
        "dimension": 1536,
        "metric": "cosine", 
        "metadata": ["type", "category", "importance"]
    },
    "documents": {
        "dimension": 1536,
        "metric": "cosine",
        "metadata": ["title", "source", "tags"]
    }
}
```

#### 图索引

```cypher
// 创建用户知识图谱
CREATE INDEX ON :User(id);
CREATE INDEX ON :Person(name);
CREATE INDEX ON :Project(name);
CREATE INDEX ON :Skill(name);
```

---

## 4. 感知引擎设计

### 4.1 感知引擎架构

```
┌─────────────────────────────────────────────────────────────────┐
│                      感知引擎 (Perception Engine)                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐     │
│    │  意图识别   │    │  情绪识别   │    │  上下文    │     │
│    │  Intent    │    │  Emotion    │    │  Context   │     │
│    │  Detector  │    │  Detector  │    │  Analyzer │     │
│    └──────────────┘    └──────────────┘    └──────────────┘     │
│            │                  │                  │                    │
│            └──────────────────┼──────────────────┘                    │
│                             │                                   │
│                    ┌────────▼────────┐                          │
│                    │   需求预测    │                          │
│                    │   Need       │                          │
│                    │   Predictor │                          │
│                    └─────────────┘                          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2 意图识别 (Intent Detection)

#### 支持的意图类型

| 意图 | 子类型 | 描述 |
|------|--------|------|
| **query** | information, definition, explanation | 用户在询问信息 |
| **task** | create, update, delete, schedule | 用户在下达任务 |
| **chat** | casual, emotional, social | 用户在闲聊 |
| **help** | explicit, implicit | 用户需要帮助 |
| **share** | experience, news, feelings | 用户在分享 |
| **feedback** | positive, negative, suggestion | 用户在反馈 |

#### 意图识别流程

```
用户输入
    │
    ▼
┌─────────────────┐
│  文本预处理    │ ─── 分词 / 清洗 / 标准化
└────────┬──────┘
         │
         ▼
┌─────────────────┐
│  规则匹配       │ ─── 触发词匹配 + 模式识别
└────────┬──────┘
         │
         ▼
┌─────────────────┐
│  LLM 推断       │ ─── 语义理解 + 上下文推理
└────────┬──────┘
         │
         ▼
       意图结果
```

### 4.3 情绪识别 (Emotion Detection)

#### 情绪分类

```
Primary Emotions (主要情绪):
├── joy 😊 - 开心、愉悦
├── interest 🤔 - 感兴趣、好奇
├── surprise 😲 - 惊讶、意外
├── sadness 😢 - 难过、沮丧
├── anger 😠 - 生气、不满
├── fear 😨 - 害怕、担心
└── disgust 🤢 - 厌恶、反感

Secondary Emotions (复合情绪):
├── concern 😟 - 担心
├── frustration 😤 - 挫折感  
├── excitement 🎉 - 兴奋
├── loneliness 😔 - 孤独
├── overwhelm 😵 - 压力山大
└── reassurance 😊 - 释然、安慰
```

#### 情绪分析输出

```python
emotion_analysis = {
    "primary_emotion": "joy",
    "intensity": 0.8,  # 0-1
    "secondary_emotion": "excitement",
    "confidence": 0.85,
    "triggers": ["提到了旅游", "使用了感叹号"],
    "suggested_response": "enthusiastic_acknowledgment"
}
```

### 4.4 主动服务触发系统

#### 触发条件

| 触发类型 | 检测条件 | 响应策略 |
|----------|----------|----------|
| **日期提醒** | 当前日期 = 用户重要日期 | 提前祝福/提醒 |
| **习惯发现** | 检测到重复行为模式 | 主动建议优化 |
| **情绪关怀** | 检测到负面情绪 | 关心/安慰 |
| **偏好推荐** | 识别到潜在兴趣 | 相关推荐 |
| **知识更新** | 用户提到新信息 | 主动确认/记录 |
| **帮助感知** | 用户遇到困难 | 主动提供帮助 |
| **沉默关怀** | 用户长时间沉默 | 主动关心 |

#### 触发规则示例

```python
triggers = [
    {
        "name": "birthday_reminder",
        "condition": "today in user.important_dates AND date_type = 'birthday'",
        "timing": "at_start_of_day",
        "priority": "high",
        "response_template": "warm_birthday_wish"
    },
    {
        "name": "loneliness_check",
        "condition": "user_emotion in ['loneliness', 'sadness'] AND interaction_count < 3",
        "timing": "every_3_days",
        "priority": "medium", 
        "response_template": "caring_check_in"
    },
    {
        "name": "work_streak_care",
        "condition": "user_working_hours > 8 AND recent_interactions = 'work_only'",
        "timing": "after_work_hours",
        "priority": "medium",
        "response_template": "health_reminder"
    }
]
```

---

## 5. 技术架构

### 5.1 技术栈

| 层级 | 组件 | 技术选型 | 备注 |
|------|------|----------|------|
| **API 层** | REST API | FastAPI | 异步高性能 |
| **API 层** | WebSocket | FastAPI ws | 实时对话 |
| **LLM 层** | 大语言模型 | OpenAI API / Claude | 可切换 |
| **向量库** | 向量存储 | Pinecone / Qdrant | 语义检索 |
| **图库** | 关系存储 | Neo4j | 知识图谱 |
| **关系库** | 结构化存储 | PostgreSQL | 主数据 |
| **缓存** | 实时缓存 | Redis | 工作记忆 |
| **消息队列** | 事件队列 | Redis Streams | 异步事件 |
| **部署** | 容器化 | Docker + K8s | 可扩展 |

### 5.2 系统组件

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐       │
│   │   Web/API   │    │   WebSocket  │    │    CLI      │       │
│   │   Server    │    │   Handler   │    │   Client   │       │
│   └──────┬──────┘    └──────┬──────┘    └──────┬──────┘       │
│          │                   │                   │              │
│          └───────────────────┼───────────────────┘              │
│                              │                                  │
│                    ┌─────────▼─────────┐                      │
│                    │   Gateway /       │                      │
│                    │   Rate Limiter     │                      │
│                    └─────────┬─────────┘                      │
│                              │                                  │
│   ┌──────────────────────────┼──────────────────────────────────┐ │
│   │                  核心服务层                       │        │
│   │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐  │        │
│   │  │Conversation│ │Memory    │ │Perception│ │Action  │  │        │
│   │  │ Manager  │ │ Manager  │ │ Engine   │ │Planner │  │        │
│   │  └──────────┘ └──────────┘ └──────────┘ └────────┘  │        │
│   │        │         │          │          │         │          │        │
│   │        └─────────┴──────────┴─────────┴────────┘          │        │
│   │                        │                              │        │
│   │  ┌─────────────────────┴──────────────────────────┐│        │
│   │  │              Memory Service Layer                 ││        │
│   │  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌────────┐  ││        │
│   │  │  │Working │ │Episodic │ │Semantic │ │Procedural│ │        │
│   │  │  │Memory  │ │Memory  │ │Memory  │ │Memory │  ││        │
│   │  │  └─────────┘ └─────────┘ └─────────┘ └────────┘  ││        │
│   │  └───────────────────────────────────────────────┘│        │
│   │                        │                              │        │
│   │  ┌─────────────────────┴──────────────────────────┐│        │
│   │  │              Knowledge Service Layer       ││        │
│   │  │  ┌─────────┐ ┌─────────┐ ┌─────────┐     ││        │
│   │  │  │VectorDB │ │GraphDB  │ │SQL DB   │     ││        │
│   │  │  └─────────┘ └─────────┘ └─────────┘     ││        │
│   │  └────────────────────────────────────────┘│        │
│   └────────────────────────────────────────────────────┘    │
│                              │                                  │
│                    ┌─────────▼─────────┐                      │
│                    │      LLM Services   │                      │
│                    │  (OpenAI/Claude)  │                      │
│                    └──────────────────┘                      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 6. API 设计

### 6.1 核心 API 端点

#### 对话 API

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | /api/v1/chat | 发送聊天消息 |
| POST | /api/v1/chat/stream | 流式聊天响应 |
| GET | /api/v1/chat/history | 获取聊天历史 |
| DELETE | /api/v1/chat/history | 清除聊天历史 |

#### 记忆 API

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | /api/v1/memory | 获取用户记忆 |
| POST | /api/v1/memory | 添加新记忆 |
| PUT | /api/v1/memory/:id | 更新记忆 |
| DELETE | /api/v1/memory/:id | 删除记忆 |
| GET | /api/v1/memory/search | 语义搜索记忆 |

#### 知识库 API

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | /api/v1/knowledge | 获取知识 |
| POST | /api/v1/knowledge | 添加知识 |
| PUT | /api/v1/knowledge/:id | 更新知识 |
| DELETE | /api/v1/knowledge/:id | 删除知识 |
| GET | /api/v1/knowledge/search | 搜索知识 |

#### 用户设置 API

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | /api/v1/profile | 获取用户画像 |
| PUT | /api/v1/profile | 更新用户画像 |
| GET | /api/v1/preferences | 获取偏好设置 |
| PUT | /api/v1/preferences | 更新偏好设置 |

### 6.2 请求/响应格式

#### Chat Request

```json
{
  "message": "我今天工作好累啊",
  "stream": false,
  "context": {
    "location": "home",
    "time": "evening"
  }
}
```

#### Chat Response

```json
{
  "response": "听起来你今天很辛苦呢 💪 要不要先休息一下？我可以帮你倒杯水，或者我们聊聊天放松一下？",
  "intents_detected": ["venting", "seeking_comfort"],
  "emotions_detected": {
    "primary": "fatigue",
    "intensity": 0.7
  },
  "memory_updated": true,
  "actions_taken": ["logged_interaction", "updated_emotion"]
}
```

---

## 7. 数据模型

### 7.1 实体定义

#### User

```typescript
interface User {
  id: string;
  profile: UserProfile;
  preferences: UserPreferences;
  knowledge_graph: string;  // Neo4j node id
  created_at: Date;
  updated_at: Date;
}
```

#### Message

```typescript
interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  metadata: {
    intent?: Intent;
    emotion?: Emotion;
    tokens?: number;
  };
  timestamp: Date;
}
```

#### Episode

```typescript
interface Episode {
  id: string;
  user_id: string;
  messages: Message[];
  summary: string;
  topic: string;
  sentiment_arc: Emotion[];
  key_points: string[];
  embedding: number[];
  created_at: Date;
}
```

---

## 8. 部署架构

### 8.1 开发/测试环境

```
┌─────────────────────────────────────────┐
│               Local Dev                │
├─────────────────────────────────────────┤
│  [API Server] ←→ [Mock Services]      │
│       ↓                                  │
│  [SQLite] [NetworkX] [In-Memory]       │
└─────────────────────────────────────────┘
```

### 8.2 生产环境

```
┌─────────────────────────────────────────────────────────────────┐
│                      Production                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│     ┌──────────────┐                                            │
│     │ Load Balancer│                                            │
│     └──────┬──────┘                                            │
│            │                                                   │
│     ┌──────▼──────┐                                             │
│     │ API Gateway │                                            │
│     │  (Kong/AWS) │                                            │
│     └──────┬──────┘                                            │
│            │                                                   │
│     ┌──────▼──────────────────────────┐                        │
│     │     API Servers (x3)             │                        │
│     │     [Container 1,2,3]           │                        │
│     └──────┬──────────────────────────┘                        │
│            │                                                   │
│    ┌───────┼───────┐                                           │
│    ↓       ↓       ↓                                           │
│ ┌────┐ ┌────┐ ┌────┐                                         │
│ │Redis│ │ S3  │ │... │                                         │
│ │    │ │     │ │    │                                         │
│ └────┘ └────┘ └────┘                                         │
│            │                                                   │
│            ▼                                                   │
│  ┌────────────────────────────────────┐                      │
│  │         Storage Layer               │                      │
│  │  [PostgreSQL] [Pinecone] [Neo4j]    │                      │
│  └────────────────────────────────────┘                      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 附录

### A. 错误代码

| 代码 | 描述 |
|------|------|
| E1001 | 无效的请求参数 |
| E1002 | 认证失败 |
| E1003 | 权限不足 |
| E2001 | 记忆存储失败 |
| E2002 | 记忆检索失败 |
| E3001 | LLM 服务不可用 |
| E3002 | LLM 响应超时 |

### B. 配置项

```yaml
# config.yaml
app:
  name: "AI Companion"
  version: "1.0.0"
  env: "development"

llm:
  provider: "openai"
  model: "gpt-4"
  temperature: 0.7
  max_tokens: 2000

memory:
  working_memory:
    max_messages: 20
    ttl_minutes: 60
  episodic_memory:
    retention_days: 30
    chunk_size: 10

perception:
  intent_classifier:
    model: "fast"
  emotion_detector:
    sensitivity: 0.6

proactive:
  enabled: true
  check_interval_minutes: 30
```

---

*文档版本: 1.0*
*最后更新: 2026-04-16*