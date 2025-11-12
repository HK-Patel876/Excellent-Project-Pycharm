try:
	from backend.app.db.database import get_db, SessionLocal, engine, Base  # re-export
	from backend.app.db.repos.data_repo import DataRepo
except Exception:
	# Fallback to local app.db.database definitions when backend dependencies are missing
	from .database import get_db, SessionLocal, engine, Base
	from .repos.data_repo import DataRepo

__all__ = ["get_db", "SessionLocal", "engine", "Base", "DataRepo"]
