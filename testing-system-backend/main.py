"""
Main FastAPI application
Entry point for the Testing System with Proctoring
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import settings
from database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan events - startup and shutdown
    """
    # Startup
    print("🚀 Starting Testing System API...")
    await init_db()
    print("✅ Database initialized")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API for Testing System with Proctoring",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/", tags=["Health"])
async def root():
    return {
        "message": "Testing System API is running",
        "version": settings.APP_VERSION,
        "status": "healthy"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}


# Import and include routers (will create these next)
# from routes import auth, tests, questions, sessions, proctoring, results
# app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
# app.include_router(tests.router, prefix="/api/tests", tags=["Tests"])
# app.include_router(questions.router, prefix="/api/questions", tags=["Questions"])
# app.include_router(sessions.router, prefix="/api/sessions", tags=["Test Sessions"])
# app.include_router(proctoring.router, prefix="/api/proctoring", tags=["Proctoring"])
# app.include_router(results.router, prefix="/api/results", tags=["Results"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
