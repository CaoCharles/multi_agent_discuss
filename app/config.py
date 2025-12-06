"""
app/config.py
環境變數與設定管理

使用 Pydantic BaseSettings 從環境變數或 .env 檔案載入設定。
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    應用程式設定類別
    
    所有設定會自動從環境變數或 .env 檔案載入。
    環境變數名稱會自動對應到屬性名稱（大小寫不敏感）。
    """
    
    # OpenAI API 設定
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    
    # Anthropic (Claude) API 設定
    anthropic_api_key: str = ""
    
    # Google Gemini API 設定
    gemini_api_key: str = ""
    
    # 模型名稱設定
    gpt_model: str = "gpt-4o"
    claude_model: str = "claude-sonnet-4-20250514"
    gemini_model: str = "gemini-2.0-flash-exp"
    aggregator_model: str = "gpt-4o"  # 裁判模型，預設使用 GPT
    
    # 請求超時設定（秒）
    request_timeout: float = 60.0
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    取得應用程式設定的單例實例
    
    使用 lru_cache 確保只會建立一次 Settings 物件，
    後續呼叫都會回傳同一個實例。
    """
    return Settings()
