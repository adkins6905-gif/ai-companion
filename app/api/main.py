"""
FastAPI 服务器 - API Server
提供 RESTful API 接口
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uuid

from ..core.companion import AICompanion
from ..core.models import ChatRequest, ChatResponse


# 全局companion实例
companion: AICompanion = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global companion
    
    # 启动时初始化
    companion = AICompanion()
    await companion.initialize()
    
    yield
    
    # 关闭时清理
    if companion:
        await companion.end_session()


# 创建 FastAPI 应用
app = FastAPI(
    title="AI Companion API",
    description="智能助手系统 API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ========== 根路径 ==========

@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "AI Companion API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "healthy"}


# ========== 对话 API ==========

@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    发送聊天消息
    
    处理用户消息并返回 AI 助手回复
    """
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    # 验证请求
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="消息不能为空")
    
    try:
        response = await companion.chat(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/api/v1/chat/stream")
async def chat_stream(websocket: WebSocket):
    """
    WebSocket 流式聊天
    
    支持实时对话
    """
    global companion
    
    await websocket.accept()
    
    # 创建新会话
    if not companion:
        companion = AICompanion()
    
    init_data = await companion.initialize()
    await websocket.send_json({
        "type": "init",
        "data": init_data
    })
    
    try:
        while True:
            # 接收用户消息
            data = await websocket.receive_json()
            message = data.get("message", "")
            
            if not message:
                continue
            
            # 构建请求
            request = ChatRequest(
                message=message,
                context=data.get("context", {})
            )
            
            # 处理并发送响应
            response = await companion.chat(request)
            
            await websocket.send_json({
                "type": "message",
                "data": response.to_dict()
            })
            
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })
        await websocket.close()


@app.get("/api/v1/chat/history")
async def get_chat_history(limit: int = 20):
    """
    获取聊天历史
    """
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    if not companion.current_session:
        return {"messages": []}
    
    messages = [
        msg.to_dict() 
        for msg in companion.current_session.messages[-limit:]
    ]
    
    return {
        "session_id": companion.get_session_id(),
        "messages": messages
    }


@app.delete("/api/v1/chat/history")
async def clear_chat_history():
    """
    清除聊天历史
    """
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    await companion.end_session()
    
    # 创建新会话
    await companion.initialize()
    
    return {"status": "cleared"}


# ========== 记忆 API ==========

@app.get("/api/v1/memory")
async def get_memory():
    """获取所有记忆"""
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    return await companion.get_memory()


@app.post("/api/v1/memory")
async def add_memory(content: str, category: str = "personal"):
    """
    添加新记忆
    """
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    item = await companion.add_knowledge(content, category)
    
    return item.to_dict()


@app.get("/api/v1/memory/search")
async def search_memory(q: str, limit: int = 5):
    """搜索记忆"""
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    items = await companion.search_knowledge(q)
    
    return {
        "query": q,
        "results": [item.to_dict() for item in items]
    }


# ========== 用户画像 API ==========

@app.get("/api/v1/profile")
async def get_profile():
    """获取用户画像"""
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    if not companion.user_profile:
        raise HTTPException(status_code=404, detail="用户画像不存在")
    
    return companion.user_profile.to_dict()


@app.put("/api/v1/profile")
async def update_profile(data: dict):
    """更新用户画像"""
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    profile = await companion.update_profile(data)
    
    return profile.to_dict()


# ========== 知识库 API ==========

@app.get("/api/v1/knowledge")
async def get_knowledge(limit: int = 20):
    """获取知识库"""
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    items = await companion.knowledge_service.get_all()
    
    return {
        "count": len(items),
        "items": [item.to_dict() for item in items[-limit:]]
    }


@app.post("/api/v1/knowledge")
async def add_knowledge(
    content: str,
    category: str = "personal",
    tags: list = None
):
    """添加知识"""
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    item = await companion.add_knowledge(content, category, tags)
    
    return item.to_dict()


@app.get("/api/v1/knowledge/search")
async def search_knowledge(q: str, limit: int = 5):
    """搜索知识"""
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    items = await companion.search_knowledge(q)
    
    return {
        "query": q,
        "results": [item.to_dict() for item in items]
    }


# ========== 统计 API ==========

@app.get("/api/v1/stats")
async def get_stats():
    """获取系统统计"""
    global companion
    
    if not companion:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    return await companion.get_stats()


# ========== 运行配置 ==========

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )