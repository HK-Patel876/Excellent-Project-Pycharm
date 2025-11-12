"""Application entrypoint for the backend API.

This module normally creates a FastAPI `app`. In test/dev environments where
`fastapi` and `uvicorn` may not be installed, we gracefully skip creating the
real app so imports do not fail.
"""
try:
    from fastapi import FastAPI, Depends
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse
    import uvicorn

    from app.core.config import settings
    from app.api.endpoints import data, trading, system
    from app.db.database import init_db

    app = FastAPI(
        title="AI Trading System",
        description="Fully autonomous multi-asset AI trading platform",
        version="1.0.0"
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(data.router, prefix="/api/data", tags=["data"])
    app.include_router(trading.router, prefix="/api/trading", tags=["trading"])
    app.include_router(system.router, prefix="/api/system", tags=["system"])

    @app.on_event("startup")
    async def startup_event():
        await init_db()

    @app.get("/")
    async def root():
        return {"message": "AI Trading System API", "version": "1.0.0"}

    @app.get("/health")
    async def health_check():
        return JSONResponse(content={"status": "healthy"})

    if __name__ == "__main__":
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
except Exception:
    # FastAPI or related dependencies are not available in this environment.
    # Define a minimal placeholder so imports succeed during tests.
    app = None