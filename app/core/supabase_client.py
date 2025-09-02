"""
Supabase 클라이언트 설정
인증 및 데이터베이스 연동
"""

from supabase import create_client, Client
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class SupabaseClient:
    """Supabase 클라이언트 래퍼"""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self.service_client: Optional[Client] = None
    
    def get_client(self) -> Client:
        """일반 클라이언트 반환 (anon key 사용)"""
        if not self.client:
            if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
                raise ValueError("Supabase URL과 Key가 설정되지 않았습니다")
            
            self.client = create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_KEY
            )
            logger.info("Supabase 클라이언트가 초기화되었습니다")
        
        return self.client
    
    def get_service_client(self) -> Client:
        """서비스 역할 클라이언트 반환 (service key 사용)"""
        if not self.service_client:
            if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_KEY:
                raise ValueError("Supabase URL과 Service Key가 설정되지 않았습니다")
            
            self.service_client = create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_SERVICE_KEY
            )
            logger.info("Supabase 서비스 클라이언트가 초기화되었습니다")
        
        return self.service_client
    
    def set_session(self, access_token: str, refresh_token: str):
        """세션 설정"""
        client = self.get_client()
        client.auth.set_session(access_token, refresh_token)
    
    async def sign_in_with_password(self, email: str, password: str):
        """이메일/비밀번호로 로그인"""
        client = self.get_client()
        return client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
    
    async def sign_up_with_password(self, email: str, password: str, **metadata):
        """이메일/비밀번호로 회원가입"""
        client = self.get_client()
        return client.auth.sign_up({
            "email": email,
            "password": password,
            "options": {
                "data": metadata
            } if metadata else None
        })
    
    async def sign_in_with_oauth(self, provider: str):
        """OAuth 로그인"""
        client = self.get_client()
        return client.auth.sign_in_with_oauth({
            "provider": provider
        })
    
    async def sign_out(self):
        """로그아웃"""
        client = self.get_client()
        return client.auth.sign_out()
    
    async def refresh_session(self):
        """세션 갱신"""
        client = self.get_client()
        return client.auth.refresh_session()
    
    def get_user(self):
        """현재 사용자 정보 조회"""
        client = self.get_client()
        return client.auth.get_user()


# 전역 Supabase 클라이언트 인스턴스
supabase_client = SupabaseClient()

# 의존성 함수들
def get_supabase() -> Client:
    """FastAPI 의존성으로 사용할 Supabase 클라이언트"""
    return supabase_client.get_client()

def get_supabase_service() -> Client:
    """FastAPI 의존성으로 사용할 Supabase 서비스 클라이언트"""
    return supabase_client.get_service_client()