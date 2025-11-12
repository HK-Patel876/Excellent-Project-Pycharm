"""Provide AIService wrapper: try to import the backend implementation;
if the heavy dependencies (TensorFlow) are not available provide a
lightweight fallback implementation so the project remains importable.
"""
try:
	from backend.app.services.ai_service import AIService  # type: ignore
except Exception:
	# Fallback AIService
	class AIService:
		def __init__(self):
			self.models = {}

		async def prepare_data(self, data):
			return [], []

		async def train_model(self, symbol: str, data) -> bool:
			# No-op training in fallback
			return False

		async def predict(self, symbol: str, market_state):
			# Return a neutral TradingDecision-like dict when full Pydantic model
			# is not available/necessary during import-time checks.
			return {
				'symbol': symbol,
				'action': 'HOLD',
				'confidence': 0.0,
				'reason': 'Fallback AIService (tensorflow not installed)'
			}

__all__ = ["AIService"]
