"""
환경 설정 관리
Pydantic Settings를 사용한 환경 변수 관리
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """애플리케이션 설정"""
    
    # 기본 설정
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    API_VERSION: str = "v1"
    
    # CORS 설정
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",  # React 개발 서버
        "http://127.0.0.1:3000",
        "https://localhost:3000",
    ]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    
    # Supabase 설정
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    SUPABASE_SERVICE_KEY: Optional[str] = None
    
    # 데이터베이스 설정
    DATABASE_URL: Optional[str] = None
    
    # Redis 설정
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # JWT 설정
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # OpenAI 설정
    OPENAI_API_KEY: Optional[str] = None
    
    # GitHub API 설정
    GITHUB_TOKEN: Optional[str] = None
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # 로깅 설정
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json 또는 text
    
    # 보안 설정
    BCRYPT_ROUNDS: int = 12
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# 설정 인스턴스 생성
settings = Settings()

# 개발 환경에서 기본값 출력
if settings.ENVIRONMENT == "development":
    print(f"🚀 InfraViz Backend starting in {settings.ENVIRONMENT} mode")
    print(f"🔑 Supabase URL: {settings.SUPABASE_URL[:20]}..." if settings.SUPABASE_URL else "⚠️ Supabase URL not set")
    print(f"📦 Redis: {settings.REDIS_HOST}:{settings.REDIS_PORT}")
    print(f"🔐 OpenAI API: {'✓ Configured' if settings.OPENAI_API_KEY else '⚠️ Not configured'}")