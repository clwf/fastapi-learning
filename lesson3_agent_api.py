"""
FastAPI 第三课：把 Agent 封装成 API
别人通过 HTTP 请求就能调用你的智能客服
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()

# ============================================
# 创建 FastAPI 应用
# ============================================

app = FastAPI(title="智能客服 API", version="1.0")

# ============================================
# 创建 AI 客户端（全局只创建一次）
# ============================================

llm = ChatOpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
    model="deepseek-chat",
    temperature=0,
)

# 简单的对话历史存储（每个用户独立）
chat_histories: dict[str, list] = {}


# ============================================
# 定义请求和响应格式
# ============================================

class ChatRequest(BaseModel):
    """用户请求格式"""
    message: str
    user_id: str = "default"


class ChatResponse(BaseModel):
    """返回格式"""
    reply: str
    emotion: str
    status: str


# ============================================
# 工具函数
# ============================================

def analyze_emotion(message: str) -> str:
    """情绪分析"""
    result = llm.invoke([
        SystemMessage(content="你是一个情绪分析专家。只回复一个词：正面、负面或中性。"),
        HumanMessage(content=message),
    ])
    return result.content.strip()


def generate_reply(message: str, history: list) -> str:
    """生成回复（带历史对话）"""
    messages = [SystemMessage(content="你是一个友好的智能客服助手。简洁回答问题，不超过150字。")]
    recent = history[-4:] if len(history) > 4 else history
    for msg in recent:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(HumanMessage(content=f"[之前说]: {msg['content'][:80]}"))
    messages.append(HumanMessage(content=message))
    result = llm.invoke(messages)
    return result.content.strip()


# ============================================
# 接口定义
# ============================================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """对话接口"""
    user_id = request.user_id
    message = request.message

    # 获取用户的历史对话
    if user_id not in chat_histories:
        chat_histories[user_id] = []
    history = chat_histories[user_id]

    # 情绪分析
    emotion = analyze_emotion(message)

    # 负面情绪转人工
    if emotion == "负面":
        reply = "非常抱歉给您带来不好的体验，已为您转接人工客服，请稍候..."
        chat_histories[user_id].append({"role": "user", "content": message})
        chat_histories[user_id].append({"role": "assistant", "content": reply})
        return ChatResponse(reply=reply, emotion=emotion, status="transferred")

    # 正常回复
    reply = generate_reply(message, history)
    chat_histories[user_id].append({"role": "user", "content": message})
    chat_histories[user_id].append({"role": "assistant", "content": reply})

    return ChatResponse(reply=reply, emotion=emotion, status="success")


@app.get("/history/{user_id}")
def get_history(user_id: str):
    """查看某个用户的对话历史"""
    history = chat_histories.get(user_id, [])
    return {"user_id": user_id, "messages": history, "count": len(history)}


@app.delete("/history/{user_id}")
def clear_history(user_id: str):
    """清空某个用户的对话历史"""
    chat_histories[user_id] = []
    return {"message": f"用户 {user_id} 的历史已清空"}


@app.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}
