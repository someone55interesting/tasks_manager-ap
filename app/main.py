# ФАЙЛ: app/main.py
from fastapi import FastAPI, Request, APIRouter
from contextlib import asynccontextmanager
import time
import uuid
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.cors import CORSMiddleware
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from app.core.logger import logger
from app.infrastructure.cache.redis_service import redis_client
from app.presentation.api import tasks, auth, echo, websocket
from app.presentation.exceptions import domain_exception_handler
from app.domain.exceptions import DomainException

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await redis_client.ping()
        logger.info("Redis connection established")
    except Exception as e:
        logger.exception(f"Failed to connect to Redis: {e}")
    yield
    await redis_client.aclose()

app = FastAPI(lifespan=lifespan)

# Регистрация глобального обработчика доменных ошибок
app.add_exception_handler(DomainException, domain_exception_handler)

app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=["127.0.0.1", "nginx"])
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver", "85.198.65.93"])
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start_time = time.time()
    try: response = await call_next(request)
    except Exception:
        logger.exception(f"request_id={request_id} Unhandled exception {request.method} {request.url.path}")
        raise
    
    process_time = time.time() - start_time
    logger.info(f"request_id={request_id} {request.method} {request.url.path} query={dict(request.query_params)} status={response.status_code} time={process_time:.4f}s")
    response.headers["X-Request-ID"] = request_id
    return response

# Версионирование API! (Best practice 2026)
api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(tasks.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(echo.router)
api_v1_router.include_router(websocket.router)

app.include_router(api_v1_router)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
