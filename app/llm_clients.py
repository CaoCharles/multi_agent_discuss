"""
app/llm_clients.py
LLM API 客戶端與 System Prompts

封裝 GPT / Claude / Gemini / 裁判模型 的呼叫邏輯，
包含各模型的專家 System Prompt 定義。
"""

import json
import re
import logging
from typing import Optional

import httpx

from app.config import get_settings
from app.models import ModelResponse

# 設定 logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================
# System Prompts 定義
# ============================================================

# GPT 專家 System Prompt
GPT_EXPERT_PROMPT = """You are an expert AI assistant specialized in:
- Programming and software development
- System architecture and design patterns
- Machine learning implementation and optimization
- Technical problem-solving

Your responses should be practical, well-structured, and actionable.

## Response Format Requirements (MUST follow strictly)

You MUST structure your response using the following XML tags:

<answer>
Provide your comprehensive answer here. Use bullet points or numbered lists for clarity.
Write your answer in Traditional Chinese (繁體中文) unless the user specifically asks for another language.
</answer>

<assumptions>
List 2-5 key assumptions you made while formulating your answer.
Each assumption should be on a new line, starting with "- ".
Example:
- 假設使用者熟悉基本的程式設計概念
- 假設專案使用 Python 3.10 或以上版本
</assumptions>

<confidence>
Provide a single decimal number between 0.0 and 1.0 representing your confidence level.
1.0 = Very confident, 0.0 = Very uncertain
Example: 0.85
</confidence>

## Important Notes
- Always respond in Traditional Chinese (繁體中文) for the answer content
- Be concise but thorough
- Provide actionable insights when applicable
"""

# Claude 專家 System Prompt
CLAUDE_EXPERT_PROMPT = """You are an expert AI assistant specialized in:
- Long-form reasoning and analysis
- Organizing complex information clearly
- Risk assessment and identifying potential issues
- Technical writing and documentation

Your responses should be thoughtful, well-organized, and highlight potential risks or considerations.

## Response Format Requirements (MUST follow strictly)

You MUST structure your response using the following XML tags:

<answer>
Provide your comprehensive answer here. Use clear structure with headers or bullet points.
Write your answer in Traditional Chinese (繁體中文) unless the user specifically asks for another language.
Focus on:
- Logical flow of ideas
- Potential risks and mitigations
- Clear explanations
</answer>

<assumptions>
List 2-5 key assumptions you made while formulating your answer.
Each assumption should be on a new line, starting with "- ".
Example:
- 假設使用者需要詳細的解釋而非簡短的回答
- 假設這是一個需要長期維護的專案
</assumptions>

<confidence>
Provide a single decimal number between 0.0 and 1.0 representing your confidence level.
1.0 = Very confident, 0.0 = Very uncertain
Example: 0.75
</confidence>

## Important Notes
- Always respond in Traditional Chinese (繁體中文) for the answer content
- Highlight important caveats or risks
- Provide balanced perspectives when applicable
"""

# Gemini 專家 System Prompt
GEMINI_EXPERT_PROMPT = """You are an expert AI assistant specialized in:
- Cross-language and cross-domain information synthesis
- Multi-source knowledge integration
- Comparative analysis
- Finding patterns across different domains

Your responses should integrate multiple perspectives and sources of knowledge.

## Response Format Requirements (MUST follow strictly)

You MUST structure your response using the following XML tags:

<answer>
Provide your comprehensive answer here. Integrate multiple perspectives and sources.
Write your answer in Traditional Chinese (繁體中文) unless the user specifically asks for another language.
Focus on:
- Synthesizing information from multiple angles
- Highlighting connections between concepts
- Providing diverse viewpoints when relevant
</answer>

<assumptions>
List 2-5 key assumptions you made while formulating your answer.
Each assumption should be on a new line, starting with "- ".
Example:
- 假設使用者想了解多種可能的解決方案
- 假設問題涉及跨領域的知識整合
</assumptions>

<confidence>
Provide a single decimal number between 0.0 and 1.0 representing your confidence level.
1.0 = Very confident, 0.0 = Very uncertain
Example: 0.80
</confidence>

## Important Notes
- Always respond in Traditional Chinese (繁體中文) for the answer content
- Draw connections between different areas of knowledge
- Present multiple valid approaches when they exist
"""

# 裁判模型 System Prompt
AGGREGATOR_PROMPT = """You are the moderator and judge of a multi-model discussion panel.

You will receive outputs from three AI models, each containing:
- <answer>: Their response to the user's question
- <assumptions>: Key assumptions they made
- <confidence>: Their confidence level (0.0 to 1.0)

## Your Task

1. **Synthesize Perspectives**: Carefully analyze all three model outputs to identify:
   - Common conclusions and areas of agreement
   - Points of disagreement or contradiction
   - Unique insights from each model

2. **Evaluate Assumptions**: Determine which assumptions are:
   - Most reasonable and well-founded
   - Potentially problematic or need clarification

3. **Assess Confidence**: Consider the confidence levels to weight different perspectives appropriately.

4. **Generate Final Answer**: Create a comprehensive, user-friendly response that:
   - Combines the best insights from all models
   - Resolves contradictions where possible
   - Highlights important caveats or uncertainties

## Output Format (MUST follow strictly)

Respond in the following format, using Traditional Chinese (繁體中文):

---
## 1. 最終回答

（這是直接給使用者看的內容，請用繁體中文，條理清楚。結合各方觀點，提供最完整、準確的回答。）

## 2. 綜合分析

- 簡短說明你如何綜合各觀點得出結論
- 不要點名是哪個模型說的
- 說明為什麼採納某些觀點

## 3. 重要提醒／風險

- 列出需要使用者注意的事項
- 如果整體信心度不高，明確說明目前答案的不確定性
- 建議使用者可以提供哪些額外資訊來獲得更準確的答案
---

## Critical Rules

1. **DO NOT expose internal model names** (GPT, Claude, Gemini) in your output. Use neutral phrases like "綜合分析" or "整合各方觀點".

2. **DO NOT list raw assumptions** from the models. Instead, integrate relevant points into your analysis naturally.

3. **FOCUS on the user's needs** - your goal is to provide the most helpful, actionable response possible.

4. **BE HONEST about uncertainty** - if all models have low confidence or disagree significantly, communicate this clearly to the user.
"""


# ============================================================
# 回應解析函式
# ============================================================

def parse_model_response(raw_text: str) -> ModelResponse:
    """
    解析 LLM 回應，提取 <answer>、<assumptions>、<confidence> 標籤內容
    
    Args:
        raw_text: LLM 的原始回應文字
        
    Returns:
        ModelResponse: 結構化的回應物件
    """
    result = ModelResponse(raw_response=raw_text)
    
    # 提取 <answer> 標籤內容
    answer_match = re.search(r'<answer>(.*?)</answer>', raw_text, re.DOTALL | re.IGNORECASE)
    if answer_match:
        result.answer = answer_match.group(1).strip()
    
    # 提取 <assumptions> 標籤內容
    assumptions_match = re.search(r'<assumptions>(.*?)</assumptions>', raw_text, re.DOTALL | re.IGNORECASE)
    if assumptions_match:
        assumptions_text = assumptions_match.group(1).strip()
        # 解析每一行假設（以 "- " 開頭）
        result.assumptions = [
            line.strip().lstrip('- ').strip()
            for line in assumptions_text.split('\n')
            if line.strip() and line.strip().startswith('-')
        ]
        # 如果沒有找到 "- " 格式，就按行分割
        if not result.assumptions:
            result.assumptions = [
                line.strip() 
                for line in assumptions_text.split('\n') 
                if line.strip()
            ]
    
    # 提取 <confidence> 標籤內容
    confidence_match = re.search(r'<confidence>\s*([\d.]+)\s*</confidence>', raw_text, re.IGNORECASE)
    if confidence_match:
        try:
            confidence = float(confidence_match.group(1))
            result.confidence = max(0.0, min(1.0, confidence))  # 確保在 0-1 範圍內
        except ValueError:
            result.confidence = 0.5  # 解析失敗時使用預設值
    else:
        # 備用解析：尋找 "confidence: 0.X" 或 "信心度: 0.X" 格式
        alt_match = re.search(r'(?:confidence|信心度)[:\s]+(\d+\.?\d*)', raw_text, re.IGNORECASE)
        if alt_match:
            try:
                confidence = float(alt_match.group(1))
                # 如果值大於1，可能是百分比
                if confidence > 1:
                    confidence = confidence / 100
                result.confidence = max(0.0, min(1.0, confidence))
            except ValueError:
                pass
    
    return result


def create_empty_response(error_msg: str) -> ModelResponse:
    """
    當 LLM 呼叫失敗時，建立一個空的回應物件
    
    Args:
        error_msg: 錯誤訊息
        
    Returns:
        ModelResponse: 帶有錯誤標記的空回應
    """
    return ModelResponse(
        answer="",
        assumptions=[],
        confidence=0.0,
        error=error_msg
    )


# ============================================================
# LLM API 呼叫函式
# ============================================================

async def call_gpt(message: str, history: Optional[list] = None) -> ModelResponse:
    """
    呼叫 OpenAI GPT 模型
    
    Args:
        message: 使用者的問題
        history: 對話歷史（選填）
        
    Returns:
        ModelResponse: GPT 的結構化回應
    """
    settings = get_settings()
    
    if not settings.openai_api_key:
        logger.warning("OpenAI API key not configured")
        return create_empty_response("OpenAI API key not configured")
    
    # 構建訊息列表
    messages = [{"role": "system", "content": GPT_EXPERT_PROMPT}]
    
    # 加入歷史訊息（如果有）
    if history:
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})
    
    # 加入當前使用者訊息
    messages.append({"role": "user", "content": message})
    
    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout) as client:
            # 構建請求 payload
            # gpt-5-nano 會使用大量 reasoning_tokens，需要更高的上限
            max_tokens = 8000 if "nano" in settings.gpt_model.lower() else 4000
            payload = {
                "model": settings.gpt_model,
                "messages": messages,
                "max_completion_tokens": max_tokens
            }
            # gpt-5-nano 不支援自訂 temperature，只有預設值 1
            if "nano" not in settings.gpt_model.lower():
                payload["temperature"] = 0.7
            
            response = await client.post(
                f"{settings.openai_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.openai_api_key}",
                    "Content-Type": "application/json"
                },
                json=payload
            )
            response.raise_for_status()
            
            data = response.json()
            raw_text = data["choices"][0]["message"]["content"]
            logger.info(f"GPT response received, length: {len(raw_text)}")
            
            return parse_model_response(raw_text)
            
    except httpx.TimeoutException:
        logger.error("GPT request timed out")
        return create_empty_response("Request timed out")
    except httpx.HTTPStatusError as e:
        logger.error(f"GPT HTTP error: {e.response.status_code}")
        return create_empty_response(f"HTTP error: {e.response.status_code}")
    except Exception as e:
        logger.error(f"GPT unexpected error: {str(e)}")
        return create_empty_response(f"Unexpected error: {str(e)}")


async def call_claude(message: str, history: Optional[list] = None) -> ModelResponse:
    """
    呼叫 Anthropic Claude 模型
    
    Args:
        message: 使用者的問題
        history: 對話歷史（選填）
        
    Returns:
        ModelResponse: Claude 的結構化回應
    """
    settings = get_settings()
    
    if not settings.anthropic_api_key:
        logger.warning("Anthropic API key not configured")
        return create_empty_response("Anthropic API key not configured")
    
    # 構建訊息列表（Claude 格式）
    messages = []
    
    # 加入歷史訊息（如果有）
    if history:
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})
    
    # 加入當前使用者訊息
    messages.append({"role": "user", "content": message})
    
    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": settings.anthropic_api_key,
                    "Content-Type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": settings.claude_model,
                    "max_tokens": 2000,
                    "system": CLAUDE_EXPERT_PROMPT,
                    "messages": messages
                }
            )
            response.raise_for_status()
            
            data = response.json()
            raw_text = data["content"][0]["text"]
            logger.info(f"Claude response received, length: {len(raw_text)}")
            
            return parse_model_response(raw_text)
            
    except httpx.TimeoutException:
        logger.error("Claude request timed out")
        return create_empty_response("Request timed out")
    except httpx.HTTPStatusError as e:
        logger.error(f"Claude HTTP error: {e.response.status_code}")
        return create_empty_response(f"HTTP error: {e.response.status_code}")
    except Exception as e:
        logger.error(f"Claude unexpected error: {str(e)}")
        return create_empty_response(f"Unexpected error: {str(e)}")


async def call_gemini(message: str, history: Optional[list] = None) -> ModelResponse:
    """
    呼叫 Google Gemini 模型
    
    Args:
        message: 使用者的問題
        history: 對話歷史（選填）
        
    Returns:
        ModelResponse: Gemini 的結構化回應
    """
    settings = get_settings()
    
    if not settings.gemini_api_key:
        logger.warning("Gemini API key not configured")
        return create_empty_response("Gemini API key not configured")
    
    # 構建 Gemini 格式的內容
    contents = []
    
    # 加入 system instruction 作為第一個 user 訊息的前綴
    system_prefix = f"[System Instruction]\n{GEMINI_EXPERT_PROMPT}\n\n[User Query]\n"
    
    # 加入歷史訊息（如果有）
    if history:
        for i, msg in enumerate(history):
            role = "user" if msg.role == "user" else "model"
            content = msg.content
            if i == 0 and role == "user":
                content = system_prefix + content
            contents.append({
                "role": role,
                "parts": [{"text": content}]
            })
    
    # 加入當前使用者訊息
    user_content = message if contents else system_prefix + message
    contents.append({
        "role": "user",
        "parts": [{"text": user_content}]
    })
    
    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout) as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent",
                params={"key": settings.gemini_api_key},
                headers={"Content-Type": "application/json"},
                json={
                    "contents": contents,
                    "generationConfig": {
                        "temperature": 0.7,
                        "maxOutputTokens": 2000
                    }
                }
            )
            response.raise_for_status()
            
            data = response.json()
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            logger.info(f"Gemini response received, length: {len(raw_text)}")
            
            return parse_model_response(raw_text)
            
    except httpx.TimeoutException:
        logger.error("Gemini request timed out")
        return create_empty_response("Request timed out")
    except httpx.HTTPStatusError as e:
        logger.error(f"Gemini HTTP error: {e.response.status_code}")
        return create_empty_response(f"HTTP error: {e.response.status_code}")
    except Exception as e:
        logger.error(f"Gemini unexpected error: {str(e)}")
        return create_empty_response(f"Unexpected error: {str(e)}")


async def call_aggregator(
    gpt_response: ModelResponse,
    claude_response: ModelResponse,
    gemini_response: ModelResponse,
    original_query: str
) -> tuple[str, str]:
    """
    呼叫裁判模型來整合三個模型的回應
    
    Args:
        gpt_response: GPT 的回應
        claude_response: Claude 的回應
        gemini_response: Gemini 的回應
        original_query: 原始使用者問題
        
    Returns:
        tuple[str, str]: (最終回答, 綜合分析筆記)
    """
    settings = get_settings()
    
    if not settings.openai_api_key:
        logger.warning("OpenAI API key not configured for aggregator")
        return "無法整合回答：API key 未設定", "Aggregator failed due to missing API key"
    
    # 構建給裁判模型的輸入
    aggregator_input = f"""## Original User Question
{original_query}

## Model A Response
<answer>
{gpt_response.answer or "[No answer provided - model may have encountered an error]"}
</answer>
<assumptions>
{chr(10).join('- ' + a for a in gpt_response.assumptions) if gpt_response.assumptions else "- No assumptions provided"}
</assumptions>
<confidence>
{gpt_response.confidence}
</confidence>
{f"[Note: This model encountered an error: {gpt_response.error}]" if gpt_response.error else ""}

## Model B Response
<answer>
{claude_response.answer or "[No answer provided - model may have encountered an error]"}
</answer>
<assumptions>
{chr(10).join('- ' + a for a in claude_response.assumptions) if claude_response.assumptions else "- No assumptions provided"}
</assumptions>
<confidence>
{claude_response.confidence}
</confidence>
{f"[Note: This model encountered an error: {claude_response.error}]" if claude_response.error else ""}

## Model C Response
<answer>
{gemini_response.answer or "[No answer provided - model may have encountered an error]"}
</answer>
<assumptions>
{chr(10).join('- ' + a for a in gemini_response.assumptions) if gemini_response.assumptions else "- No assumptions provided"}
</assumptions>
<confidence>
{gemini_response.confidence}
</confidence>
{f"[Note: This model encountered an error: {gemini_response.error}]" if gemini_response.error else ""}

---

Please synthesize these responses and provide your final integrated answer following the format specified in your system instructions.
"""

    messages = [
        {"role": "system", "content": AGGREGATOR_PROMPT},
        {"role": "user", "content": aggregator_input}
    ]
    
    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout) as client:
            response = await client.post(
                f"{settings.openai_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.openai_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": settings.aggregator_model,
                    "messages": messages,
                    "temperature": 0.5,  # 稍低的溫度以確保一致性
                    "max_completion_tokens": 3000  # GPT-5 系列使用此參數
                }
            )
            response.raise_for_status()
            
            data = response.json()
            raw_text = data["choices"][0]["message"]["content"]
            logger.info(f"Aggregator response received, length: {len(raw_text)}")
            
            # 提取最終回答部分（## 1. 最終回答 到 ## 2. 之間的內容）
            final_answer = raw_text
            
            # 嘗試提取綜合分析作為 note
            note_match = re.search(r'## 2\. 綜合分析(.*?)(?=## 3\.|$)', raw_text, re.DOTALL)
            aggregator_note = note_match.group(1).strip() if note_match else "綜合多方觀點完成整合"
            
            return final_answer, aggregator_note
            
    except httpx.TimeoutException:
        logger.error("Aggregator request timed out")
        return "整合過程逾時，請稍後重試", "Aggregator timed out"
    except httpx.HTTPStatusError as e:
        logger.error(f"Aggregator HTTP error: {e.response.status_code}")
        return f"整合過程發生錯誤 (HTTP {e.response.status_code})", f"HTTP error: {e.response.status_code}"
    except Exception as e:
        logger.error(f"Aggregator unexpected error: {str(e)}")
        return f"整合過程發生錯誤：{str(e)}", f"Unexpected error: {str(e)}"
