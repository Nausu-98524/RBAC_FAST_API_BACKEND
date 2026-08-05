from app.core.responses import APIResponse
from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.api.v1.router import api_router
from app.db.session import async_session_local
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
# from app.api.v1.router import api_router
from app.db.init_db import create_tables, init_db_and_seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Generate tables if they don't exist in Neon DB
    await create_tables()
    
    # 2. Seed initial navigation structure and Admin credentials
    async with async_session_local() as db:
        await init_db_and_seed(db)
        
    yield



app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan
)


# Setup CORS middleware for local frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global error formatting
@app.exception_handler(HTTPException)
async def http_exc_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=APIResponse(
            success=False,
            message=str(exc.detail),
            errors={"detail": exc.detail}
        ).model_dump()
    )


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc : RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=APIResponse(
            success=False,
            message="Validation error",
            errors=exc.errors()
        ).model_dump()
    )

@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc:Exception):
    return JSONResponse(
        status_code=500,
        content=APIResponse(
            success=False,
            message="Internal server error",
            errors={"detail": "Something went wrong"}
        ).model_dump()
    )
    

# Register aggregated endpoints
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health")
def read_root():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "api_prefix": settings.API_V1_STR
    }