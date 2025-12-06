# Multi-LLM Discussion Backend

一個多模型協作的聊天後端 API，使用 GPT、Claude、Gemini 三個 LLM 進行討論，並由裁判模型整合成最終答案。

## 專案結構

```
multi_agent_discuss/
├── .venv/                    # Python 3.13 虛擬環境
├── app/
│   ├── __init__.py
│   ├── config.py             # 環境變數與設定
│   ├── models.py             # Pydantic 請求／回應模型
│   ├── llm_clients.py        # LLM API 客戶端與 System Prompts
│   ├── orchestrator.py       # 多模型協作流程
│   └── main.py               # FastAPI 進入點
├── .env                      # 環境變數（需自行建立）
├── .env.example              # 環境變數範本
├── requirements.txt          # Python 依賴
└── README.md
```

## 安裝步驟

### 1. 建立虛擬環境（使用 uv）

```bash
# 安裝 uv（如果尚未安裝）
curl -LsSf https://astral.sh/uv/install.sh | sh

# 建立 Python 3.13 虛擬環境
uv venv .venv --python 3.13

# 啟動虛擬環境
source .venv/bin/activate
```

### 2. 安裝依賴

```bash
uv pip install -r requirements.txt
```

### 3. 設定環境變數

複製範本並填入你的 API keys：

```bash
cp .env.example .env
```

編輯 `.env` 檔案：

```env
# OpenAI API Configuration
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1

# Anthropic (Claude) API Configuration
ANTHROPIC_API_KEY=your-anthropic-api-key-here

# Google Gemini API Configuration
GEMINI_API_KEY=your-gemini-api-key-here

# Model Configuration
GPT_MODEL=gpt-4o
CLAUDE_MODEL=claude-sonnet-4-20250514
GEMINI_MODEL=gemini-2.0-flash-exp
AGGREGATOR_MODEL=gpt-4o
```

## 啟動伺服器

```bash
# 開發模式（自動重載）
uvicorn app.main:app --reload

# 指定 port
uvicorn app.main:app --reload --port 8000

# 生產模式
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

啟動後可以訪問：

- API 文件：http://localhost:8000/docs
- 健康檢查：http://localhost:8000/health

## API 使用

### POST /api/chat

主要聊天端點，接收使用者問題並回傳整合後的答案。

**Request:**

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "什麼是機器學習？請用簡單的方式解釋。"
  }'
```

**完整 Request 格式（包含可選參數）:**

```json
{
  "user_id": "user-123",
  "message": "什麼是機器學習？",
  "history": [
    {"role": "user", "content": "前一輪的問題"},
    {"role": "assistant", "content": "前一輪的回答"}
  ]
}
```

**Response:**

```json
{
  "final_answer": "## 1. 最終回答\n\n機器學習是...\n\n## 2. 綜合分析\n\n- 整合各方觀點...\n\n## 3. 重要提醒\n\n- 建議進一步了解...",
  "debug": {
    "gpt": {
      "answer": "機器學習是一種...",
      "assumptions": ["假設使用者是初學者"],
      "confidence": 0.85,
      "error": null
    },
    "claude": {
      "answer": "機器學習（ML）是...",
      "assumptions": ["假設需要清楚的解釋"],
      "confidence": 0.80,
      "error": null
    },
    "gemini": {
      "answer": "機器學習是人工智慧的...",
      "assumptions": ["假設需要多角度說明"],
      "confidence": 0.82,
      "error": null
    },
    "aggregator_note": "綜合三個模型的觀點..."
  }
}
```

### 其他端點

- `GET /` - API 基本資訊
- `GET /health` - 健康檢查
- `GET /api/models` - 列出目前設定的模型

## 多模型協作流程

1. **接收問題**：使用者透過 `/api/chat` 送出問題
2. **並行呼叫**：同時呼叫 GPT、Claude、Gemini 三個專家模型
3. **收集回應**：各模型回傳結構化的 `answer`、`assumptions`、`confidence`
4. **裁判整合**：裁判模型（預設 GPT）綜合三個回應產生最終答案
5. **回傳結果**：將最終答案與除錯資訊回傳給前端

## 錯誤處理

- 如果某個模型呼叫失敗（timeout 或 HTTP error），不會導致整個 API 失敗
- 失敗的模型會以「空答案 + 低信心度」代替，並在 debug 中標註錯誤
- 裁判模型會根據可用的回應進行整合

## 開發筆記

- 使用 `asyncio.gather` 並行呼叫 LLM 以縮短延遲
- 使用 `httpx.AsyncClient` 進行非同步 HTTP 請求
- 預留了第二輪互評流程的 TODO（見 `orchestrator.py`）

## License

MIT
