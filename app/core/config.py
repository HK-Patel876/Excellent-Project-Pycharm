"""Provide application settings; prefer backend implementation but fall back
to lightweight defaults when pydantic or the backend config isn't available.
"""
try:
	from backend.app.core.config import settings  # type: ignore
except Exception:
	class _DefaultSettings:
		API_V1_STR = "/api/v1"
		PROJECT_NAME = "AI Trading System"
		DATABASE_URL = "sqlite:///./trading.db"
		ALPACA_API_KEY = "demo_key"
		ALPACA_SECRET_KEY = "demo_secret"
		ALPACA_BASE_URL = "https://paper-api.alpaca.markets"
		SECRET_KEY = "dev-secret-key"

	settings = _DefaultSettings()

__all__ = ["settings"]
