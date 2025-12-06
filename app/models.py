"""
app/models.py
Pydantic 請求與回應模型定義

定義 API 端點的 request/response schema，
以及內部使用的資料結構。
"""

from typing import Optional
from pydantic import BaseModel, Field


# ============================================================
# 聊天歷史相關模型
# ============================================================

class ChatMessage(BaseModel):
    """
    聊天歷史中的單一訊息
    """
    role: str = Field(..., description="訊息角色：'user' 或 'assistant'")
    content: str = Field(..., description="訊息內容")


# ============================================================
# API 請求模型
# ============================================================

class ChatRequest(BaseModel):
    """
    /api/chat 端點的請求格式
    """
    user_id: Optional[str] = Field(default=None, description="選填的使用者 ID")
    message: str = Field(..., description="使用者的問題內容")
    history: Optional[list[ChatMessage]] = Field(
        default=None, 
        description="選填的聊天歷史記錄"
    )


# ============================================================
# 模型回應相關結構
# ============================================================

class ModelResponse(BaseModel):
    """
    單一 LLM 模型的結構化回應
    
    每個專家模型（GPT、Claude、Gemini）都會回傳這個格式，
    包含答案、假設、信心度。
    """
    answer: str = Field(default="", description="模型的回答內容")
    assumptions: list[str] = Field(
        default_factory=list, 
        description="模型做出的重要假設（2-5 條）"
    )
    confidence: float = Field(
        default=0.0, 
        ge=0.0, 
        le=1.0, 
        description="模型對回答的信心度（0-1）"
    )
    error: Optional[str] = Field(
        default=None, 
        description="如果呼叫失敗，記錄錯誤訊息"
    )
    raw_response: Optional[str] = Field(
        default=None,
        description="模型的原始回應文字（用於除錯）"
    )


# ============================================================
# Debug 資訊
# ============================================================

class DebugInfo(BaseModel):
    """
    除錯資訊，包含各模型的原始回應
    """
    gpt: ModelResponse = Field(..., description="GPT 模型的回應")
    claude: ModelResponse = Field(..., description="Claude 模型的回應")
    gemini: ModelResponse = Field(..., description="Gemini 模型的回應")
    aggregator_note: str = Field(
        default="", 
        description="裁判模型如何綜合的簡短描述"
    )


# ============================================================
# API 回應模型
# ============================================================

class ChatResponse(BaseModel):
    """
    /api/chat 端點的回應格式
    """
    final_answer: str = Field(..., description="整合後給使用者看的最終答案")
    debug: DebugInfo = Field(..., description="除錯資訊，包含各模型的回應細節")
