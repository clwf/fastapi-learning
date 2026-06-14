"""
FastAPI 第二课：POST 接口
接收 JSON 请求体，返回处理结果
"""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="POST 接口示例")


# ============================================
# 定义请求体的格式（用 Pydantic）
# ============================================

class ChatRequest(BaseModel):
    """用户的请求格式"""
    message: str
    user_id: str = "anonymous"    # 有默认值，可以不传


class ChatResponse(BaseModel):
    """返回给用户的格式"""
    reply: str
    status: str


# ============================================
# POST 接口
# ============================================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """接收用户消息，返回回复"""
    reply = f"收到你的消息：{request.message}，来自用户：{request.user_id}"
    return ChatResponse(reply=reply, status="success")


@app.post("/calculate")
def calculate(request: ChatRequest):
    """接收数学表达式，返回计算结果"""
    try:
        allowed = set("0123456789+-*/.() ")
        if not all(c in allowed for c in request.message):
            return {"result": "不支持的表达式", "status": "error"}
        result = eval(request.message)
        return {"result": str(result), "status": "success"}
    except Exception as e:
        return {"result": str(e), "status": "error"}


@app.get("/health")
def health_check():
    """健康检查接口，运维用来确认服务是否正常"""
    return {"status": "ok"}
