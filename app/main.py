"""
FastAPI application entrypoint.

Wires together routers, CORS, custom middleware, and global exception
handlers.
"""
import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import auth, tasks
from app.config import settings
from app.core.exceptions import AppException
from app.middleware.logging_middleware import RequestLoggingMiddleware

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "A Smart Student Task & Study Planner API — register, log in, "
        "and manage study tasks with categories, priorities, deadlines, "
        "and a dashboard of your progress."
    ),
)

# --- CORS -------------------------------------------------------------
origins = (
    ["*"] if settings.ALLOWED_ORIGINS.strip() == "*" else settings.ALLOWED_ORIGINS.split(",")
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Custom request logging / timing middleware -----------------------
app.add_middleware(RequestLoggingMiddleware)

# --- Routers ------------------------------------------------------------
app.include_router(auth.router)
app.include_router(tasks.router)


# --- Global exception handlers ------------------------------------------
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": exc.message},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation error",
            "errors": jsonable_encoder(exc.errors(), exclude={"ctx"}),
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logging.getLogger("app.error").exception("Unhandled exception")
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": "Internal server error"},
    )


@app.get("/", tags=["Health"])
def root():
    """Simple health-check / welcome endpoint."""
    return {
        "message": f"{settings.APP_NAME} is running",
        "docs": "/docs",
        "version": settings.APP_VERSION,
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
