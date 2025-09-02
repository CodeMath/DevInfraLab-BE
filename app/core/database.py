"""
데이터베이스 연결 및 설정
Supabase PostgreSQL 연결 관리
"""

from typing import AsyncGenerator, Optional
import asyncpg
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class Database:
    """데이터베이스 연결 관리 클래스"""
    
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
    
    async def create_pool(self) -> None:
        """데이터베이스 연결 풀 생성"""
        try:
            if not settings.DATABASE_URL:
                # Supabase URL에서 PostgreSQL URL 구성
                if settings.SUPABASE_URL and settings.SUPABASE_SERVICE_KEY:
                    # Supabase URL을 PostgreSQL 형식으로 변환
                    supabase_url = settings.SUPABASE_URL.replace("https://", "")
                    database_url = f"postgresql://postgres:{settings.SUPABASE_SERVICE_KEY}@{supabase_url}:5432/postgres"
                    settings.DATABASE_URL = database_url
                else:
                    raise ValueError("DATABASE_URL 또는 Supabase 설정이 필요합니다")
            
            self.pool = await asyncpg.create_pool(
                settings.DATABASE_URL,
                min_size=1,
                max_size=10,
                command_timeout=60,
                server_settings={
                    'jit': 'off'
                }
            )
            logger.info("데이터베이스 연결 풀이 생성되었습니다")
            
        except Exception as e:
            logger.error(f"데이터베이스 연결 실패: {e}")
            raise
    
    async def close_pool(self) -> None:
        """데이터베이스 연결 풀 종료"""
        if self.pool:
            await self.pool.close()
            logger.info("데이터베이스 연결 풀이 종료되었습니다")
    
    async def get_connection(self) -> AsyncGenerator[asyncpg.Connection, None]:
        """데이터베이스 연결 반환"""
        if not self.pool:
            await self.create_pool()
        
        async with self.pool.acquire() as connection:
            yield connection

# 전역 데이터베이스 인스턴스
database = Database()

# 의존성 함수
async def get_db_connection():
    """FastAPI 의존성으로 사용할 데이터베이스 연결"""
    async for connection in database.get_connection():
        yield connection