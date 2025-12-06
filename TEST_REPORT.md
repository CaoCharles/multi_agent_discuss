# Multi-LLM Discussion Backend - 完整測試報告

**測試日期**: 2025-12-05  
**測試環境**: macOS, Python 3.13, FastAPI, Next.js 16

---

## 一、後端 API 測試

### 環境設定

| 服務 | API Key | 模型 |
|------|---------|------|
| OpenAI | ✅ 已設定 | gpt-5-nano / gpt-5.1 |
| Anthropic | ✅ 已設定 | claude-sonnet-4-20250514 |
| Google | ✅ 已設定 | gemini-2.5-flash |

### 端點測試結果

| 端點 | 方法 | 狀態 |
|------|------|------|
| `/` | GET | ✅ 200 |
| `/health` | GET | ✅ 200 |
| `/api/models` | GET | ✅ 200 |
| `/api/chat` | POST | ✅ 200 |

---

## 二、發現的問題與修正

### 問題 1: GPT-5-nano 回應為空

**現象**:
- GPT 顯示 0% 信心度與「無回答」
- HTTP 回應為 200，但 content 為空

**根本原因**:
GPT-5-nano 使用大量的 `reasoning_tokens`（內部思考），導致 `max_completion_tokens: 2000` 不夠用，實際輸出 tokens 為 0。

**修正方案**:
將 `gpt-5-nano` 的 `max_completion_tokens` 從 2000 提升到 8000。

```python
# 修正前
"max_completion_tokens": 2000

# 修正後
max_tokens = 8000 if "nano" in settings.gpt_model.lower() else 4000
```

### 問題 2: Gemini 信心度解析為 0

**現象**:
- Gemini 回答正常，但信心度顯示 0%
- 原始回應有 `<confidence>0.95</confidence>`，但因格式變異未被解析

**修正方案**:
新增備用解析邏輯，支援 `confidence: X.X` 等替代格式。

---

## 三、前端網頁測試

### 問題截圖

![問題截圖：GPT 和 Gemini 無回答](docs/screenshot_issue.png)

上圖顯示在提問「你認為Agentic AI的未來是什麼？」時：
- **GPT**: 0% / 無回答
- **Claude**: 78% / 正常回答
- **Gemini**: 0% / 無回答

### 修正後測試結果

修正 `max_completion_tokens` 後重新測試：

```
=== 測試結果 ===

GPT:
  信心度: 0.65
  回答長度: 1301 字
  錯誤: None

Claude:
  信心度: 0.78
  回答長度: 1296 字

Gemini:
  信心度: 0.95
  回答長度: 1685 字
```

✅ **所有模型都成功回應！**

---

## 四、修正的程式碼

### `app/llm_clients.py`

#### 修正 1: 增加 max_completion_tokens

```python
# gpt-5-nano 會使用大量 reasoning_tokens，需要更高的上限
max_tokens = 8000 if "nano" in settings.gpt_model.lower() else 4000
payload = {
    "model": settings.gpt_model,
    "messages": messages,
    "max_completion_tokens": max_tokens
}
```

#### 修正 2: 改進信心度解析

```python
# 備用解析：尋找 "confidence: 0.X" 或 "信心度: 0.X" 格式
alt_match = re.search(r'(?:confidence|信心度)[:\s]+(\d+\.?\d*)', raw_text, re.IGNORECASE)
if alt_match:
    confidence = float(alt_match.group(1))
    if confidence > 1:
        confidence = confidence / 100
    result.confidence = max(0.0, min(1.0, confidence))
```

---

## 五、測試總結

| 測試項目 | 修正前 | 修正後 |
|----------|--------|--------|
| GPT 回應 | ❌ 空回應 | ✅ 1301 字 |
| Claude 回應 | ✅ 正常 | ✅ 正常 |
| Gemini 回應 | ⚠️ 信心度 0 | ✅ 95% |
| 裁判整合 | ⚠️ 部分數據 | ✅ 完整整合 |

### 結論

**問題已完全修復**。主要問題是 `gpt-5-nano` 的 reasoning tokens 消耗過多，導致實際輸出為空。將 token 上限提高後，所有模型都能正常回應。
