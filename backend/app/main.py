from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.app.api.v1.api import api_router
from backend.app.core.config import settings
from backend.app.core.logging import StructuredLoggingMiddleware, logger
from backend.app.services.ai_stubs import ai_pipeline


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events: Load AI models once at startup, clean shutdown."""
    logger.info("Initializing JANADHWANI backend services...")
    # Load AI models once at startup
    ai_pipeline.load_models()
    logger.info("AI Service Pipeline initialized (Phase 3 stubs active).")
    yield
    logger.info("Shutting down JANADHWANI backend services...")


app = FastAPI(
    title="JANADHWANI API",
    description="AI-Powered Kannada Public Grievance Intelligence and Management System API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# 1. Structured Logging Middleware
app.add_middleware(StructuredLoggingMiddleware)

# 2. CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 3. Secure Exception Handlers (No stack traces exposed in responses)
@app.exception_handler(StarletteHTTPException)
def http_exception_handler(request: Request, exc: StarletteHTTPException):
    request_id = getattr(request.state, "request_id", "unknown")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "HTTP_ERROR",
            "detail": exc.detail,
            "request_id": request_id
        }
    )


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.warning(f"Validation failure for request {request_id}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "VALIDATION_ERROR",
            "detail": exc.errors(),
            "request_id": request_id
        }
    )


@app.exception_handler(Exception)
def unhandled_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"Internal server error for request {request_id}: {type(exc).__name__}: {str(exc)}")
    # Deliberately conceal raw stack traces from client response
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "detail": "An internal server error occurred. Please contact system administrator.",
            "request_id": request_id
        }
    )


# 4. Health Check Endpoint
@app.get("/api/health", tags=["Health"], status_code=status.HTTP_200_OK)
async def health_check():
    """System health check endpoint."""
    return {
        "status": "healthy",
        "service": "JANADHWANI API",
        "environment": settings.ENVIRONMENT,
        "ai_models_loaded": ai_pipeline.loaded,
        "language_pipeline": "direct_kannada_nlp"
    }


# 5. Include API v1 Router
app.include_router(api_router, prefix="/api")
