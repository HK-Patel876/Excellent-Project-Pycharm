"""Re-export database utilities from backend.app.db.database and provide
small ORM models used by the repo layers when the backend models are not
present.
"""
from datetime import datetime
__all__ = ["get_db", "SessionLocal", "engine", "Base", "TradingOrder", "Position", "init_db"]

# Try to use SQLAlchemy if available
try:
	from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine
	from sqlalchemy.orm import declarative_base, sessionmaker

	try:
		from backend.app.db.database import get_db, SessionLocal, engine, Base  # type: ignore
	except Exception:
		# Local in-memory SQLite setup
		engine = create_engine("sqlite:///:memory:")
		SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
		Base = declarative_base()

		def get_db():
			db = SessionLocal()
			try:
				yield db
			finally:
				db.close()

	# Define minimal ORM models expected by the repo layer
	class TradingOrder(Base):
		__tablename__ = 'trading_orders'
		id = Column(Integer, primary_key=True, index=True)
		order_id = Column(String, unique=True, index=True, nullable=False)
		symbol = Column(String, index=True)
		order_type = Column(String)
		side = Column(String)
		quantity = Column(Float)
		price = Column(Float, nullable=True)
		status = Column(String)
		filled_quantity = Column(Float, default=0)
		filled_price = Column(Float, nullable=True)
		created_at = Column(DateTime, default=datetime.utcnow)
		updated_at = Column(DateTime, default=datetime.utcnow)

	class Position(Base):
		__tablename__ = 'positions'
		id = Column(Integer, primary_key=True, index=True)
		symbol = Column(String, unique=True, index=True)
		quantity = Column(Float)
		entry_price = Column(Float)
		current_price = Column(Float)
		unrealized_pnl = Column(Float, default=0)
		realized_pnl = Column(Float, default=0)
		side = Column(String)
		created_at = Column(DateTime, default=datetime.utcnow)
		updated_at = Column(DateTime, default=datetime.utcnow)

	def init_db():
		Base.metadata.create_all(bind=engine)

except Exception:
	# SQLAlchemy not available: provide lightweight fallbacks
	engine = None
	SessionLocal = None
	Base = object

	def get_db():
		# Yield a dummy None to satisfy callers expecting a generator
		yield None

	# Simple dataclass-like fallbacks for TradingOrder and Position
	class TradingOrder:
		def __init__(self, **kwargs):
			self.__dict__.update(kwargs)

	class Position:
		def __init__(self, **kwargs):
			self.__dict__.update(kwargs)

	def init_db():
		# No-op when SQLAlchemy isn't installed
		return None

