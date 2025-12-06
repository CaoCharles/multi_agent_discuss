"""
app/main.py
FastAPI 應用程式進入點

定義 API 路由與應用程式設定。
使用方式：uvicorn app.main:app --reload
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import ChatRequest, ChatResponse
from app.orchestrator import run_discussion
from app.config import get_settings

# 設定 logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    應用程式生命週期管理
    
    在啟動時驗證設定，在關閉時清理資源。
    """
    # 啟動時執行
    settings = get_settings()
    logger.info("=" * 50)
    logger.info("Multi-LLM Discussion Backend Starting...")
    logger.info("=" * 50)
    
    # 檢查 API keys 設定狀態（不顯示實際值）
    api_status = {
        "OpenAI": "✓" if settings.openai_api_key else "✗",
        "Anthropic": "✓" if settings.anthropic_api_key else "✗",
        "Gemini": "✓" if settings.gemini_api_key else "✗",
    }
    logger.info(f"API Keys Status: {api_status}")
    logger.info(f"GPT Model: {settings.gpt_model}")
    logger.info(f"Claude Model: {settings.claude_model}")
    logger.info(f"Gemini Model: {settings.gemini_model}")
    logger.info(f"Aggregator Model: {settings.aggregator_model}")
    logger.info("=" * 50)
    
    yield
    
    # 關閉時執行
    logger.info("Multi-LLM Discussion Backend Shutting Down...")


# 建立 FastAPI 應用程式實例
app = FastAPI(
    title="Multi-LLM Discussion Backend",
    description="""
    一個多模型協作的聊天後端 API。
    
    使用多個 LLM（GPT、Claude、Gemini）進行討論，
    並由裁判模型整合成最終答案。
    """,
    version="1.0.0",
    lifespan=lifespan
)

# 設定 CORS（讓前端可以跨域存取）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生產環境應該限制來源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# API 路由
# ============================================================

@app.get("/")
async def root():
    """
    根路徑：提供 API 基本資訊
    """
    return {
        "service": "Multi-LLM Discussion Backend",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """
    健康檢查端點
    """
    settings = get_settings()
    return {
        "status": "healthy",
        "api_keys_configured": {
            "openai": bool(settings.openai_api_key),
            "anthropic": bool(settings.anthropic_api_key),
            "gemini": bool(settings.gemini_api_key),
        }
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    主要聊天端點：接收使用者問題，回傳整合後的答案
    
    ## 流程說明
    
    1. 接收使用者的問題（`message`）
    2. 並行呼叫 GPT、Claude、Gemini 三個專家模型
    3. 各模型回傳結構化的回應（答案、假設、信心度）
    4. 裁判模型整合三個模型的回應
    5. 回傳最終整合答案與除錯資訊
    
    ## Request Body
    
    - `user_id` (optional): 使用者 ID（用於追蹤）
    - `message` (required): 使用者的問題內容
    - `history` (optional): 對話歷史記錄
    
    ## Response
    
    - `final_answer`: 整合後的最終答案
    - `debug`: 各模型的原始回應，用於開發除錯
    """
    
    logger.info(f"Received chat request from user: {request.user_id or 'anonymous'}")
    logger.info(f"Message: {request.message[:100]}...")
    
    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )
    
    try:
        # 執行多模型討論流程
        response = await run_discussion(
            message=request.message,
            history=request.history
        )
        
        logger.info("Chat request completed successfully")
        return response
        
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing your request: {str(e)}"
        )


# ============================================================
# 開發用端點（可選）
# ============================================================

@app.get("/api/models")
async def list_models():
    """
    列出目前設定的模型（開發除錯用）
    """
    settings = get_settings()
    return {
        "gpt_model": settings.gpt_model,
        "claude_model": settings.claude_model,
        "gemini_model": settings.gemini_model,
        "aggregator_model": settings.aggregator_model,
    }
