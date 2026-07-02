"""
Pydantic 请求/响应模型
"""

from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    """对话请求"""
    message: str
    session_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    """对话响应"""
    success: bool
    message: str
    session_id: str