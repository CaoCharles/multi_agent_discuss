"""
app/orchestrator.py
多模型協作流程編排

實作多 LLM 討論與整合的核心流程：
1. 接收使用者問題
2. 並行呼叫 GPT / Claude / Gemini
3. 收集各模型回應
4. 呼叫裁判模型整合
5. 回傳最終結果
"""

import asyncio
import logging
from typing import Optional

from app.models import ChatMessage, ModelResponse, DebugInfo, ChatResponse
from app.llm_clients import call_gpt, call_claude, call_gemini, call_aggregator

# 設定 logging
logger = logging.getLogger(__name__)


async def run_discussion(
    message: str,
    history: Optional[list[ChatMessage]] = None
) -> ChatResponse:
    """
    執行多模型討論流程
    
    這是核心的協作流程，包含以下步驟：
    1. 接收使用者問題
    2. 並行呼叫三個專家模型（GPT、Claude、Gemini）
    3. 收集各模型的結構化回應
    4. 呼叫裁判模型整合所有回應
    5. 組裝並回傳最終結果
    
    Args:
        message: 使用者的問題內容
        history: 對話歷史（選填）
        
    Returns:
        ChatResponse: 包含最終回答和除錯資訊的回應物件
    """
    
    logger.info(f"Starting multi-model discussion for query: {message[:100]}...")
    
    # ============================================================
    # 步驟 2：並行呼叫三個專家模型
    # ============================================================
    
    logger.info("Step 2: Calling expert models in parallel...")
    
    # 使用 asyncio.gather 並行執行所有模型呼叫
    # return_exceptions=True 確保單一模型失敗不會導致整體失敗
    results = await asyncio.gather(
        call_gpt(message, history),
        call_claude(message, history),
        call_gemini(message, history),
        return_exceptions=True
    )
    
    # 處理結果，如果有例外則轉換為錯誤回應
    gpt_response: ModelResponse
    claude_response: ModelResponse
    gemini_response: ModelResponse
    
    if isinstance(results[0], Exception):
        logger.error(f"GPT call raised exception: {results[0]}")
        gpt_response = ModelResponse(
            answer="",
            assumptions=[],
            confidence=0.0,
            error=str(results[0])
        )
    else:
        gpt_response = results[0]
    
    if isinstance(results[1], Exception):
        logger.error(f"Claude call raised exception: {results[1]}")
        claude_response = ModelResponse(
            answer="",
            assumptions=[],
            confidence=0.0,
            error=str(results[1])
        )
    else:
        claude_response = results[1]
    
    if isinstance(results[2], Exception):
        logger.error(f"Gemini call raised exception: {results[2]}")
        gemini_response = ModelResponse(
            answer="",
            assumptions=[],
            confidence=0.0,
            error=str(results[2])
        )
    else:
        gemini_response = results[2]
    
    logger.info(
        f"Expert model responses collected: "
        f"GPT(conf={gpt_response.confidence}, err={gpt_response.error}), "
        f"Claude(conf={claude_response.confidence}, err={claude_response.error}), "
        f"Gemini(conf={gemini_response.confidence}, err={gemini_response.error})"
    )
    
    # ============================================================
    # 步驟 3：呼叫裁判模型整合
    # ============================================================
    
    logger.info("Step 3: Calling aggregator model...")
    
    final_answer, aggregator_note = await call_aggregator(
        gpt_response=gpt_response,
        claude_response=claude_response,
        gemini_response=gemini_response,
        original_query=message
    )
    
    logger.info("Aggregator response received, assembling final response...")
    
    # ============================================================
    # 步驟 4：組裝最終回應
    # ============================================================
    
    debug_info = DebugInfo(
        gpt=gpt_response,
        claude=claude_response,
        gemini=gemini_response,
        aggregator_note=aggregator_note
    )
    
    response = ChatResponse(
        final_answer=final_answer,
        debug=debug_info
    )
    
    logger.info("Multi-model discussion completed successfully")
    
    return response


# ============================================================
# TODO: 第二輪互評流程（未來擴充）
# ============================================================
#
# 未來可以在此加入「互評與修正版答案」的流程：
#
# async def run_peer_review_round(
#     gpt_response: ModelResponse,
#     claude_response: ModelResponse,
#     gemini_response: ModelResponse,
#     original_query: str
# ) -> tuple[ModelResponse, ModelResponse, ModelResponse]:
#     """
#     第二輪互評流程
#     
#     每個模型會看到其他兩個模型的回答，然後：
#     1. 評價其他模型的優缺點
#     2. 根據其他模型的觀點修正自己的答案
#     3. 提供一個改進後的版本
#     
#     這個流程可以讓模型之間相互學習，產生更高品質的答案。
#     
#     Args:
#         gpt_response: GPT 第一輪回應
#         claude_response: Claude 第一輪回應
#         gemini_response: Gemini 第一輪回應
#         original_query: 原始問題
#         
#     Returns:
#         tuple: 三個模型的第二輪回應
#     """
#     # 實作互評 prompt
#     # 並行呼叫三個模型進行互評
#     # 回傳修正後的回應
#     pass
#
# ============================================================
