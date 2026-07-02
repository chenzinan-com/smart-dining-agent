"""
对话路由 - 支持 SSE 流式输出
"""

import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from uuid import uuid4
from datetime import datetime

import sys
import os
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.scehma.schema import ChatRequest
from app.services.agent_service import get_agent_service

logger = logging.getLogger(__name__)


router = APIRouter()


@router.post("/chat")
async def chat_stream(request: ChatRequest):
    """SSE 流式对话"""
    session_id = request.session_id or str(uuid4())
    service = get_agent_service()

    async def generate():
        yield f"data: {json.dumps({'type': 'start', 'session_id': session_id})}\n\n"
        async for chunk in service.chat_stream(request.message, session_id):
            yield f"data: {json.dumps(chunk)}\n\n"
        yield f"data: {json.dumps({'type': 'end'})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")