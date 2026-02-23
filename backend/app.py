import os
import sys
from dotenv import load_dotenv

# Load environment variables BEFORE any module imports so DATABASE_URL is set
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pre-import packages that would be shadowed by local modules in backend/src/.
# backend/src/mcp/ would shadow the mcp SDK; backend/src/logging/ shadows stdlib logging.
# backend/src/chatkit/ would shadow the chatkit SDK.
# Importing them here caches them in sys.modules before the path change below.
import mcp                       # noqa: F401 — cache real mcp SDK
import mcp.server                # noqa: F401
import agents                    # noqa: F401
import agents.mcp                # noqa: F401
from agents.mcp import MCPServerStdio  # noqa: F401 — ensure it's cached
from agents import set_tracing_disabled
set_tracing_disabled(True)  # suppress noisy OpenAI tracing calls when using Gemini key

# Add backend/src folder to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
# Add backend/src/logging to path so 'security_logging' is importable without conflicting with stdlib 'logging'
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src", "logging"))

# Absolute imports from src
from middleware.input_sanitization import InputSanitizationMiddleware
from api.auth import router as auth_router
from api.tasks import router as tasks_router
from api.chat import router as chat_router
from database_hf import create_tables

# Initialize the limiter
limiter = Limiter(key_func=get_remote_address)

def create_app() -> FastAPI:
    app = FastAPI(title="Todo API", version="1.0.0")

    # Add input sanitization middleware (should be first in the chain)
    app.add_middleware(InputSanitizationMiddleware)

    # Add rate limiting middleware
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # Add CORS middleware - more restrictive for production
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, restrict this to your frontend URL
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
    app.include_router(tasks_router, prefix="/api/tasks", tags=["Tasks"])
    app.include_router(chat_router, prefix="/api", tags=["Chat"])

    @app.get("/")
    def read_root():
        return {"message": "Todo API is running on Hugging Face Spaces!"}

    @app.on_event("startup")
    async def on_startup():
        logger.info("Initializing database tables...")
        try:
            await create_tables()
            logger.info("Database tables created successfully!")
        except Exception as e:
            logger.warning(f"Warning: Could not initialize database tables: {e}")
            # Continue startup even if DB initialization fails (for cases like connection issues)

    return app

# Create the main app instance
app = create_app()

# For Hugging Face Spaces, we'll also expose the app instance directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 7860)),
        reload=False
    )