"""
Redis 캐시 관리
"""

import json
import redis.asyncio as redis
from typing import Any, Optional, Union
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class CacheManager:
    """Redis 캐시 관리자"""
    
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
    
    async def connect(self) -> None:
        """Redis 연결"""
        try:
            self.redis = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                health_check_interval=30
            )
            # 연결 테스트
            await self.redis.ping()
            logger.info("Redis 연결이 성공했습니다")
        except Exception as e:
            logger.error(f"Redis 연결 실패: {e}")
            raise
    
    async def disconnect(self) -> None:
        """Redis 연결 해제"""
        if self.redis:
            await self.redis.close()
            logger.info("Redis 연결이 해제되었습니다")
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        ttl: int = 3600
    ) -> bool:
        """캐시 설정"""
        try:
            if not self.redis:
                await self.connect()
            
            serialized_value = json.dumps(value) if not isinstance(value, str) else value
            return await self.redis.setex(key, ttl, serialized_value)
        except Exception as e:
            logger.error(f"캐시 설정 실패 - key: {key}, error: {e}")
            return False
    
    async def get(self, key: str) -> Optional[Any]:
        """캐시 조회"""
        try:
            if not self.redis:
                await self.connect()
            
            value = await self.redis.get(key)
            if value is None:
                return None
            
            # JSON 파싱 시도
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        except Exception as e:
            logger.error(f"캐시 조회 실패 - key: {key}, error: {e}")
            return None
    
    async def delete(self, key: str) -> bool:
        """캐시 삭제"""
        try:
            if not self.redis:
                await self.connect()
            
            return bool(await self.redis.delete(key))
        except Exception as e:
            logger.error(f"캐시 삭제 실패 - key: {key}, error: {e}")
            return False
    
    async def delete_pattern(self, pattern: str) -> int:
        """패턴 매칭으로 캐시 삭제"""
        try:
            if not self.redis:
                await self.connect()
            
            keys = await self.redis.keys(pattern)
            if keys:
                return await self.redis.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"패턴 캐시 삭제 실패 - pattern: {pattern}, error: {e}")
            return 0
    
    async def exists(self, key: str) -> bool:
        """캐시 존재 확인"""
        try:
            if not self.redis:
                await self.connect()
            
            return bool(await self.redis.exists(key))
        except Exception as e:
            logger.error(f"캐시 존재 확인 실패 - key: {key}, error: {e}")
            return False
    
    async def get_or_set(
        self, 
        key: str, 
        func, 
        ttl: int = 3600
    ) -> Any:
        """캐시가 있으면 반환, 없으면 함수 실행 후 캐시 설정"""
        # 캐시 확인
        cached_value = await self.get(key)
        if cached_value is not None:
            return cached_value
        
        # 함수 실행
        result = await func() if callable(func) else func
        
        # 캐시 설정
        await self.set(key, result, ttl)
        
        return result

# 전역 캐시 매니저 인스턴스
cache_manager = CacheManager()

# 의존성 함수
async def get_cache():
    """FastAPI 의존성으로 사용할 캐시 매니저"""
    if not cache_manager.redis:
        await cache_manager.connect()
    return cache_manager