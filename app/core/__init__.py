"""Re-export core configuration from local app.core.config (with fallback)."""
from .config import settings

__all__ = ["settings"]
