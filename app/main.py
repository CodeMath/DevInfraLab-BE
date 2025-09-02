"""
InfraViz Backend - FastAPI Application
AWS 인프라 학습 플랫폼의 백엔드 서비스
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import time
import logging

from app.core.config import settings
from app.core.exceptions import CustomHTTPException
from app.auth.router import router as auth_router

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# FastAPI 앱 생성
app = FastAPI(
    title="InfraViz Backend API",
    description="AWS 인프라 학습 플랫폼 백엔드 서비스",
    version="0.1.0",
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT == "development" else None,
)

# CORS 미들웨어 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted Host 미들웨어 설정 (프로덕션용)
if settings.ENVIRONMENT == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS
    )

# 요청 로깅 미들웨어
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    logger.info(
        f"Method: {request.method} | "
        f"Path: {request.url.path} | "
        f"Status: {response.status_code} | "
        f"Process Time: {process_time:.4f}s"
    )
    
    return response

# 예외 핸들러
@app.exception_handler(CustomHTTPException)
async def custom_http_exception_handler(request: Request, exc: CustomHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_code,
            "message": exc.detail,
            "timestamp": time.time()
        }
    )

# 라우터 등록
app.include_router(auth_router, prefix="/api/auth", tags=["인증"])

# 헬스체크 엔드포인트
@app.get("/health", tags=["시스템"])
async def health_check():
    """서비스 헬스체크"""
    return {
        "status": "healthy",
        "service": "infraviz-backend",
        "version": "0.1.0",
        "timestamp": time.time()
    }

# 루트 엔드포인트
@app.get("/", tags=["시스템"])
async def root():
    """API 루트 엔드포인트"""
    return {
        "message": "InfraViz Backend API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development"
    )