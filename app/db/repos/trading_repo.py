"""Provide TradingRepo: prefer backend implementation, otherwise a lightweight
in-memory fallback so the project can run without SQLAlchemy.
"""
try:
	from backend.app.db.repos.trading_repo import TradingRepo  # type: ignore
except Exception:
	# Fallback in-memory repository
	class TradingRepo:
		def __init__(self, db=None):
			self._orders = []
			self._positions = {}

		async def create_order(self, order_data: dict):
			order = dict(order_data)
			order['id'] = len(self._orders) + 1
			order['created_at'] = None
			self._orders.append(order)
			return order

		async def get_orders(self, symbol: str = None, status: str = None, limit: int = 100):
			results = list(self._orders)
			if symbol:
				results = [o for o in results if o.get('symbol') == symbol]
			if status:
				results = [o for o in results if o.get('status') == status]
			return results[:limit]

		async def update_order_status(self, order_id: str, status: str, filled_quantity: float = None, filled_price: float = None):
			for o in self._orders:
				if o.get('order_id') == order_id or o.get('id') == order_id:
					o['status'] = status
					if filled_quantity is not None:
						o['filled_quantity'] = filled_quantity
					if filled_price is not None:
						o['filled_price'] = filled_price
					return True
			return False

		async def create_or_update_position(self, position_data: dict):
			symbol = position_data.get('symbol')
			pos = self._positions.get(symbol)
			if pos:
				pos.update(position_data)
			else:
				self._positions[symbol] = dict(position_data)
			return self._positions[symbol]

		async def get_positions(self):
			return list(self._positions.values())

__all__ = ["TradingRepo"]
