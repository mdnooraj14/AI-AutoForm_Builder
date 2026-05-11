from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from app.core.config import get_settings
from app.core.database import Base, engine
from app.routes import auth_router, documents_router, forms_router, submissions_router

settings = get_settings()

# Create tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Autoform Builder API",
    description="AI-powered Dynamic Form Builder with OCR and LLM extraction",
    version="0.1.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])

# Include routes
app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(forms_router)
app.include_router(submissions_router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to Autoform Builder API",
        "version": "0.1.0",
        "environment": settings.environment,
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "environment": settings.environment,
        "debug": settings.debug,
    }
